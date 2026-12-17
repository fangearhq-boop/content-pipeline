"""Structured per-story source harvesting for 07-content-data.json.

Produces ``stories[].sources[]`` entries of the shape::

    {"name": "U.S. Consumer Product Safety Commission",
     "url": "https://www.cpsc.gov/Recalls/...",
     "official": true,
     "found_in": ["01-research-notes.md"]}

Downstream consumers (springs-daily parenting ingest) read ``name``, ``url``
and ``official``; extra fields such as ``title``, ``publisher`` and
``found_in`` are ignored by them.

Hard rule: URLs are ONLY ever copied from text the pipeline already wrote
(research notes, fact-check log, daily brief, article HTML). Nothing here
builds, guesses, or "upgrades" a URL. A bare domain mention like
"CPSC.gov recall listing" with no http(s):// URL produces no source.
"""

import os
import re
from urllib.parse import urlsplit, urlunsplit

# Hosts treated as official. Matches the list springs-daily PR #338 uses.
OFFICIAL_SUFFIXES = ('.gov', '.mil', '.edu', '.us')
OFFICIAL_HOSTS = frozenset({
    # Pikes Peak region school districts
    'd11.org', 'asd20.org', 'd49.org', 'hsd2.org', 'wsd3.org', 'ffc8.org',
    'lewispalmer.org', 'cmsd12.org', 'mssd14.org',
    # County / utilities / library
    'elpasoco.com', 'elpasocountyhealth.org', 'csu.org', 'ppld.org',
    # Health authorities
    'aap.org', 'healthychildren.org', 'who.int',
})

# Display names for official hosts, used only when the material gives no
# better label (e.g. an <a> whose anchor text is just "cpsc.gov").
OFFICIAL_PUBLISHER_NAMES = {
    'cpsc.gov': 'U.S. Consumer Product Safety Commission',
    'cdc.gov': 'Centers for Disease Control and Prevention',
    'fda.gov': 'U.S. Food and Drug Administration',
    'nhtsa.gov': 'National Highway Traffic Safety Administration',
    'aap.org': 'American Academy of Pediatrics',
    'healthychildren.org': 'American Academy of Pediatrics (HealthyChildren.org)',
    'who.int': 'World Health Organization',
    'd11.org': 'Colorado Springs School District 11',
    'asd20.org': 'Academy District 20',
    'd49.org': 'School District 49',
    'elpasoco.com': 'El Paso County',
    'elpasocountyhealth.org': 'El Paso County Public Health',
    'ppld.org': 'Pikes Peak Library District',
    'csu.org': 'Colorado Springs Utilities',
    'coloradosprings.gov': 'City of Colorado Springs',
}

# Marker an author can put on a source line to vouch that a non-listed host
# (an organizer's or private school's own page) is the official source.
OFFICIAL_MARKER_RE = re.compile(r'\[\s*OFFICIAL\s*\]', re.IGNORECASE)

DEFAULT_MAX_SOURCES = 8

# Story headers seen in Parenting notes: "## Story 1:", "### STORY 1:",
# "### Story 1 —", "## STORY 1:". Story ids like "2A" map to story 2.
STORY_HEADER_RE = re.compile(r'^#{2,4}\s*STORY\s+(\d+)[A-Za-z]?\b.*$',
                             re.IGNORECASE | re.MULTILINE)

_URL_RE = re.compile(r'https?://[^\s<>"\'`\]\[)(|]+', re.IGNORECASE)
_HREF_RE = re.compile(r'<a\b[^>]*?href\s*=\s*["\'](https?://[^"\']+)["\'][^>]*>(.*?)</a>',
                      re.IGNORECASE | re.DOTALL)
_MD_LINK_RE = re.compile(r'\[([^\]]+)\]\((https?://[^)\s]+)\)', re.IGNORECASE)
_TRAILING_PUNCT = '.,;:!?\'"*_'


# ---------------------------------------------------------------------------
# Host / URL helpers
# ---------------------------------------------------------------------------

def host_of(url):
    try:
        host = (urlsplit(url).hostname or '').lower()
    except ValueError:
        return ''
    return host[4:] if host.startswith('www.') else host


def _host_matches(host, domain):
    return host == domain or host.endswith('.' + domain)


def is_official_host(url):
    host = host_of(url)
    if not host:
        return False
    if host.endswith(OFFICIAL_SUFFIXES):
        return True
    return any(_host_matches(host, d) for d in OFFICIAL_HOSTS)


def clean_url(raw):
    """Trim trailing punctuation that prose/markdown glues onto a URL.

    Only removes characters around the URL; never adds or rewrites path parts.
    Returns '' when the result is not a usable http(s) URL.
    """
    url = (raw or '').strip()
    while url and url[-1] in _TRAILING_PUNCT:
        url = url[:-1]
    if not re.match(r'^https?://', url, re.IGNORECASE):
        return ''
    try:
        parts = urlsplit(url)
    except ValueError:
        return ''
    if not parts.hostname or '.' not in parts.hostname:
        return ''
    return url


def dedupe_key(url):
    """Key for de-duplication: case-insensitive scheme/host, no fragment,
    no trailing slash, http/https and www. treated as the same page."""
    parts = urlsplit(url)
    path = parts.path.rstrip('/')
    return urlunsplit(('', host_of(url), path, parts.query, ''))


def parse_host_list(value):
    """Parse a comma/space separated host list from niche-config."""
    if not value:
        return set()
    if isinstance(value, (list, tuple, set)):
        items = value
    else:
        items = re.split(r'[,\s]+', str(value))
    out = set()
    for item in items:
        item = item.strip().strip('"\'').lower()
        if not item:
            continue
        if '://' in item:
            item = host_of(item)
        elif item.startswith('www.'):
            item = item[4:]
        if item:
            out.add(item.split('/')[0])
    return out


# ---------------------------------------------------------------------------
# Story splitting
# ---------------------------------------------------------------------------

def split_by_story(content):
    """Return {story_num: section_text} for any supported header style."""
    result = {}
    if not content:
        return result
    headers = list(STORY_HEADER_RE.finditer(content))
    for i, m in enumerate(headers):
        num = int(m.group(1))
        start = m.start()
        end = headers[i + 1].start() if i + 1 < len(headers) else len(content)
        section = content[start:end]
        # Stop at the next same-or-higher level non-story heading
        # (e.g. "## Publishing Schedule" after the last story).
        level = len(m.group(0)) - len(m.group(0).lstrip('#'))
        tail = re.search(r'^#{1,%d}\s+(?!STORY\b)\S' % level, section[len(m.group(0)):],
                         re.IGNORECASE | re.MULTILINE)
        if tail:
            section = section[:len(m.group(0)) + tail.start()]
        result[num] = result.get(num, '') + section
    return result


# ---------------------------------------------------------------------------
# Name extraction
# ---------------------------------------------------------------------------

def _strip_md(text):
    text = re.sub(r'<[^>]+>', ' ', text)
    text = re.sub(r'[*_`]+', '', text)
    text = OFFICIAL_MARKER_RE.sub('', text)
    text = re.sub(r'\s+', ' ', text)
    return text.strip()


def _default_name(url):
    host = host_of(url)
    for domain, name in OFFICIAL_PUBLISHER_NAMES.items():
        if _host_matches(host, domain):
            return name
    return host


def _looks_like_domain(text):
    return bool(re.fullmatch(r'(?:https?://)?(?:www\.)?[\w.-]+\.[a-z]{2,}(?:/\S*)?', text.strip(),
                             re.IGNORECASE))


def _name_from_line(line, url_start):
    """Derive title/publisher from the text before a URL on one line.

    Handles shapes seen in research notes:
      - D49: "District 49 Launches ..." — https://...
      - CPSC.gov recall listing: https://...
      - CPR News Jan 2026 (context): https://...
    Returns (name, title, publisher), any of which may be ''.
    """
    before = line[:url_start]
    before = re.sub(r'^\s*(?:[-*+]|\d+[.)])\s+', '', before)
    before = re.sub(r'^\s*(?:URL|Link|Source)s?\s*:\s*$', '', before, flags=re.IGNORECASE)
    before = _strip_md(before)
    before = re.sub(r'[\s—–:\-|(]+$', '', before).strip()
    title = ''
    publisher = ''
    q = re.search(r'["“]([^"”]{3,})["”]', before)
    if q:
        title = q.group(1).strip()
        pub = before[:q.start()]
        publisher = re.sub(r'[\s—–:\-|]+$', '', pub).strip()
    elif ':' in before:
        publisher, _, rest = before.partition(':')
        publisher = publisher.strip()
        title = rest.strip()
    else:
        publisher = before
    if publisher.lower() in ('url', 'link', 'source', 'sources'):
        publisher = ''
    name = title or publisher
    if name and _looks_like_domain(name):
        name = ''
    return name, title, publisher


# ---------------------------------------------------------------------------
# Extraction
# ---------------------------------------------------------------------------

def extract_sources_from_markdown(text, origin):
    """Every http(s) URL literally present in markdown text, with a label."""
    found = []
    if not text:
        return found
    for line in text.splitlines():
        vouched = bool(OFFICIAL_MARKER_RE.search(line))
        md_spans = []
        for m in _MD_LINK_RE.finditer(line):
            url = clean_url(m.group(2))
            md_spans.append((m.start(), m.end()))
            if url:
                label = _strip_md(m.group(1))
                found.append(_make(url, '' if _looks_like_domain(label) else label,
                                   label, '', origin, vouched))
        for m in _URL_RE.finditer(line):
            if any(s <= m.start() < e for s, e in md_spans):
                continue
            url = clean_url(m.group(0))
            if not url:
                continue
            name, title, publisher = _name_from_line(line, m.start())
            found.append(_make(url, name, title, publisher, origin, vouched))
    return found


def extract_sources_from_html(html, origin):
    """URLs from <a href> anchors (with anchor text), then bare URLs in text."""
    found = []
    if not html:
        return found
    seen = set()
    for m in _HREF_RE.finditer(html):
        url = clean_url(m.group(1))
        if not url:
            continue
        label = _strip_md(m.group(2))
        name = '' if (not label or _looks_like_domain(label)) else label
        found.append(_make(url, name, label if name else '', '', origin, False))
        seen.add(url)
    text_only = re.sub(r'<a\b[^>]*>.*?</a>', ' ', html, flags=re.IGNORECASE | re.DOTALL)
    text_only = re.sub(r'<[^>]+>', ' ', text_only)
    for m in _URL_RE.finditer(text_only):
        url = clean_url(m.group(0))
        if url and url not in seen:
            found.append(_make(url, '', '', '', origin, False))
            seen.add(url)
    return found


def _make(url, name, title, publisher, origin, vouched):
    entry = {
        'name': name or _default_name(url),
        'url': url,
        'official': bool(vouched or is_official_host(url)),
        'found_in': [origin],
    }
    if title and title != entry['name']:
        entry['title'] = title
    if publisher and publisher != entry['name']:
        entry['publisher'] = publisher
    return entry


def rank_and_cap(candidates, exclude_hosts=None, max_sources=DEFAULT_MAX_SOURCES):
    """Drop excluded hosts, dedupe by URL, official first, cap the list.

    Order within each group (official / other) follows first appearance, so
    research-note sources come before fact-check and article links.
    """
    exclude_hosts = exclude_hosts or set()
    merged = {}
    order = []
    for c in candidates:
        host = host_of(c['url'])
        if any(_host_matches(host, ex) for ex in exclude_hosts):
            continue
        key = dedupe_key(c['url'])
        if key in merged:
            m = merged[key]
            m['official'] = m['official'] or c['official']
            for origin in c.get('found_in', []):
                if origin not in m['found_in']:
                    m['found_in'].append(origin)
            # Prefer a real label over a host-derived default
            if m['name'] in (host, _default_name(m['url'])) and c['name'] not in (host, _default_name(c['url'])):
                m['name'] = c['name']
            continue
        merged[key] = {k: (list(v) if isinstance(v, list) else v) for k, v in c.items()}
        order.append(key)
    ranked = ([merged[k] for k in order if merged[k]['official']] +
              [merged[k] for k in order if not merged[k]['official']])
    return ranked[:max_sources]


SOURCE_FILES = ('01-research-notes.md', '06-fact-check-log.md', '00-daily-brief.md')


def harvest_story_sources(content_folder, exclude_hosts=None, max_sources=DEFAULT_MAX_SOURCES):
    """Collect real cited URLs per story from a day's content folder.

    Returns {story_num: [source, ...]}. Stories with no URL in the material
    get no entry (callers should emit an empty list).
    """
    per_story = {}

    def add(num, items):
        per_story.setdefault(num, []).extend(items)

    for fname in SOURCE_FILES:
        path = os.path.join(content_folder, fname)
        try:
            with open(path, 'r', encoding='utf-8') as f:
                content = f.read()
        except (FileNotFoundError, OSError, UnicodeDecodeError):
            continue
        for num, section in split_by_story(content).items():
            add(num, extract_sources_from_markdown(section, fname))

    for folder in (os.path.join(content_folder, 'articles'), content_folder):
        if not os.path.isdir(folder):
            continue
        for fname in sorted(os.listdir(folder)):
            m = re.match(r'article-(\d+)', fname)
            if not m or not fname.endswith('.html'):
                continue
            try:
                with open(os.path.join(folder, fname), 'r', encoding='utf-8') as f:
                    html = f.read()
            except (OSError, UnicodeDecodeError):
                continue
            add(int(m.group(1)), extract_sources_from_html(html, 'articles/' + fname
                                                          if folder.endswith('articles') else fname))

    return {num: rank_and_cap(items, exclude_hosts, max_sources)
            for num, items in per_story.items()}


def exclude_hosts_from_config(config):
    """Hosts that are the brand's own sites (self-links), never 'sources'."""
    hosts = parse_host_list(config.get('source_exclude_hosts'))
    for key in ('github_pages_url', 'site_url'):
        if config.get(key):
            h = host_of(config[key])
            # github.io pages are per-repo; only exclude the exact pages host
            if h:
                hosts.add(h)
    return hosts


# ---------------------------------------------------------------------------
# Fanrecap is discovery only (Steve, d465, 2026-12-01): "Facts engine: yes,
# Fanrecap is discovery only - every fact confirmed by another source."
# A Fanrecap article can find a story. It never confirms a fact. This does
# not change source listing above (a Fanrecap link may still be shown).
# ---------------------------------------------------------------------------


_FANRECAP_DOMAINS = ('fanrecap.com', 'fanbeat.win')
# The word, not our X handle (@CubsFanRecap) and not inside another word.
_FANRECAP_WORD_RE = re.compile(r'(?i)(?<![\w@])fan\s?recap(?:\.com)?(?!\w)')
# A full URL (scheme to the next space or closing bracket).
_FULL_URL_RE = re.compile(r'(?i)https?://[^\s<>"\'`|\])]+')
# A bare domain: labels ending in a web TLD that is not followed by a word
# character ("fanrecap.com7" is not fanrecap.com; "notes.md" is a file, not a
# host). Its path, query and fragment belong to it ("fanrecap.com?ref=espn.com"
# is one Fanrecap citation).
_WEB_TLDS = ('com', 'org', 'net', 'gov', 'edu', 'io', 'co', 'tv', 'us', 'uk', 'ca', 'au',
             'news', 'win', 'info', 'ly', 'fm', 'sport', 'jp', 'de', 'fr', 'it', 'es')
_BARE_HOST_RE = re.compile(
    r'(?i)(?<![\w@.-])((?:[a-z0-9-]+\.)+(?:' + '|'.join(_WEB_TLDS) + r'))(?![\w-])'
    r'(?:[/?#][^\s|)\]]*)?')
_QUOTED_RE = re.compile(r'"[^"]*"|“[^”]*”|‘[^’]*’')
# Placeholder for one parsed citation (private-use characters, never in logs).
_CITE_RE = re.compile('(\\d+)')
# A citation that was not checked, is missing, or is only hoped for does not
# confirm. A cue anywhere in a clause negates every citation in that clause;
# a cue inside parentheses negates only the parenthetical.
_NEGATED_RE = re.compile(
    r'(?i)\b(?:not|never|nor|neither|pending|unverified|unconfirmed|unavailable|'
    r'paywall(?:ed)?|need(?:s|ed)?|required?|requires|possibl[ey]|maybe|perhaps|probably|'
    r'likely|might|reportedly|rumou?red|unclear|unknown|tbd|todo|to[ -]do|'
    r'to (?:check|verify|confirm|be (?:checked|verified|confirmed))|could ?n[o\'’]t|'
    r'can(?:no|[\'’])t|unable|fail(?:ed|s)?|missing|without|lack(?:s|ing)?|await(?:ing)?|'
    r'n/a|dead link|broken link|\w+n[\'’]t)\b'
    r'|\bno\b(?:\W+\w+){0,3}?\W+(?:confirm\w*|source\w*|verif\w*|record\w*|match\w*|'
    r'report\w*|word|response|mention\w*|coverage|corroborat\w*|results?|hits?|luck)\b')
# Named outlets and official sources that confirm a fact (case-insensitive,
# whole words). Fanrecap is never on this list. Only names that are not also
# ordinary words ("the score", "marquee", "fox", "ap", "si" are left out).
_INDEPENDENT_OUTLETS = (
    'mlb stats api', 'stats api', 'mlb.com', 'press release', 'team pr',
    'cubs pr', 'cubs.com', 'series-context snapshot', 'box score', 'gamelog',
    'espn', 'the athletic', 'mlb trade rumors', 'mlbtr', 'trade rumors',
    'chicago tribune', 'tribune', 'sun-times', 'sun times', 'marquee sports network',
    'associated press', 'ap wire', 'ap news', 'reuters', 'yahoo sports', 'yahoo', 'cbs sports',
    'cbs', 'fox sports', 'nbc sports', 'nbc', 'usa today', 'baseball-reference',
    'baseball reference', 'fangraphs', 'spotrac', 'cot\'s', 'bleacher nation',
    'bleed cubbie blue', 'cubs insider', 'last word on sports', 'sports illustrated', 'on si',
    'onsi', 'thescore', 'abc news', 'cbs news', 'nbc news', 'wgn', '670 the score', 'audacy',
    'the ringer', 'bleacher report', 'the sporting news', 'sporting news', 'new york post',
    'ny post', 'wall street journal', 'new york times', 'washington post', 'formula1.com',
    'fia', 'autosport', 'motorsport.com', 'pga tour', 'pgatour.com', 'golf channel',
    'golf digest', 'atp', 'wta', 'tennis.com', 'bbc', 'sky sports', 'wikipedia',
)
_OUTLET_RE = re.compile(
    r'(?i)(?<![\w.-])(?:' + '|'.join(re.escape(o) for o in sorted(_INDEPENDENT_OUTLETS, key=len, reverse=True))
    + r')(?![\w-])')
_CLAIM_HEADER_RE = re.compile(r'(?i)^\W*(?:claim|fact|statement|item)\b')
_VERDICT_HEADER_RE = re.compile(r'(?i)status|result|verdict|verified|confidence|outcome')
_NEGATIVE_VERDICT_RE = re.compile(
    r'(?i)❌|⚠|✗|\bfail(?:ed|s)?\b|\bunverified\b|\bunverifiable\b|\bunconfirmed\b|'
    r'\bnot (?:yet )?(?:verified|confirmed|checked)\b|'
    r'\bincorrect\b|\bfalse\b|\bremoved\b|\bdropped\b|\bpending\b|\bflagged\b|\bheld\b')
# The verdict is the head of a verdict cell. What follows a dash, colon,
# parenthesis or semicolon is its explanation (often with the sources).
_VERDICT_SPLIT_RE = re.compile(r'\s[—–]\s?|[—–]|\s--?\s|:|\(|;')
_DELIM_CELL_RE = re.compile(r'^\s*:?-{2,}:?\s*$')
# Columns that quote the copy or describe the row, never a source.
_NOT_EVIDENCE_HEADER_RE = re.compile(
    r'(?i)^\W*(?:context|copy|text|excerpt|post|type|priority|#|story|stories|draft|'
    r'(?:tweet|post|copy|draft|x post)s?(?:\s+(?:text|copy|draft))?|'
    r'used in|appears in|where used|location)\W*$')


def _hosts_in(text):
    """(hosts, text with every URL and bare domain removed)."""
    hosts = []

    def full(match):
        hosts.append(host_of(match.group(0)))
        return ' '
    rest = _FULL_URL_RE.sub(full, str(text or ''))

    def bare(match):
        hosts.append(host_of('https://' + match.group(1)))
        return ' '
    rest = _BARE_HOST_RE.sub(bare, rest)
    return [h for h in hosts if h], rest


def _citations(text):
    """(hosts, prose) for ``text``.

    Each Markdown link, full URL and bare domain is parsed whole, before any
    prose splitting, and stands as one placeholder in ``prose``; ``hosts[n]``
    is the host of placeholder n, read from the parsed URL (never from its
    path, query or link label). Quoted headlines are dropped from the prose.
    """
    hosts = []

    def cite(url):
        hosts.append(host_of(url))
        return f' {len(hosts) - 1} '
    text = _MD_LINK_RE.sub(lambda m: cite(m.group(2)), str(text or ''))
    text = _FULL_URL_RE.sub(lambda m: cite(m.group(0)), text)
    text = _QUOTED_RE.sub(' ', text)
    text = _BARE_HOST_RE.sub(lambda m: cite('https://' + m.group(1)), text)
    return hosts, re.sub(r'[*_`]+', '', text)


def _verdict_head(cell):
    """The verdict words of a verdict cell, without their explanation."""
    return _VERDICT_SPLIT_RE.split(_plain(cell), 1)[0]


def _plain(text):
    """Markdown off: links become 'label url', emphasis marks go."""
    text = _MD_LINK_RE.sub(lambda m: f' {m.group(1)} {m.group(2)} ', str(text or ''))
    return re.sub(r'[*_`]+', '', text)


def is_fanrecap(text):
    """True for a Fanrecap host (any subdomain, any scheme) or the word Fanrecap."""
    hosts, rest = _hosts_in(_plain(text))
    if any(_host_matches(h, d) for h in hosts for d in _FANRECAP_DOMAINS):
        return True
    return bool(_FANRECAP_WORD_RE.search(rest))


def independent_sources(text):
    """Named non-Fanrecap sources cited affirmatively in ``text``.

    A non-Fanrecap URL host (from the parsed URL), or a recognized
    outlet/official source name. Link labels and quoted headlines are not
    sources. Citations are parsed whole first, so ``&``, ``;`` or ``+`` inside
    a URL never split it. A clause (up to ``;``, ``|``, a sentence end or a
    line break) that says its citations were not checked, are missing, or
    are only hoped for ("ESPN unavailable", "box score needed", "possible ESPN
    source", "no confirmation from ESPN and MLB.com") counts none of them.
    Default-deny: unnamed text never counts.
    """
    hosts, prose = _citations(text)
    found = []

    def collect(part):
        for m in _CITE_RE.finditer(part):
            h = hosts[int(m.group(1))]
            if h and not any(_host_matches(h, d) for d in _FANRECAP_DOMAINS):
                found.append(h)
        part = _FANRECAP_WORD_RE.sub(' ', _CITE_RE.sub(' ', part))
        found.extend(m.group(0).lower() for m in _OUTLET_RE.finditer(part))

    for clause in re.split(r'[;|\n]|\.(?:\s|$)', prose):
        if _NEGATED_RE.search(_CITE_RE.sub(' ', re.sub(r'\([^()]*\)', ' ', clause))):
            continue
        for paren in re.findall(r'\(([^()]*)\)', clause):
            if not _NEGATED_RE.search(_CITE_RE.sub(' ', paren)):
                collect(paren)
        collect(re.sub(r'\([^()]*\)', ' ', clause))
    return found


def _split_row(line):
    """Cells of one markdown table row. Escaped pipes stay in the cell."""
    line = line.strip()
    if line.startswith('|'):
        line = line[1:]
    if line.endswith('|') and not line.endswith('\\|'):
        line = line[:-1]
    return [c.strip().replace('\\|', '|') for c in re.split(r'(?<!\\)\|', line)]


def _tables(lines):
    """Yield (header cells, [row cells, ...]) for each markdown table."""
    lines = list(lines)
    i = 0
    while i < len(lines) - 1:
        header, delim = lines[i], lines[i + 1]
        if re.search(r'(?<!\\)\|', header) and re.search(r'(?<!\\)\|', delim):
            dcells = _split_row(delim)
            if dcells and all(_DELIM_CELL_RE.match(c) for c in dcells):
                rows = []
                j = i + 2
                while j < len(lines) and lines[j].strip() and re.search(r'(?<!\\)\|', lines[j]):
                    rows.append(_split_row(lines[j]))
                    j += 1
                yield _split_row(header), rows
                i = j
                continue
        i += 1


def scan_fanrecap_log(lines):
    """``(flagged claims, tables checked, rows checked)``.

    Every markdown table is read. The claim is the Claim column (else the
    first cell). Verdict columns are Status / Result / Verdict / Verified /
    Confidence. The verdict is the head of the cell, before any dash, colon,
    parenthesis or semicolon ("PASS — Note: Itoh physical pending" is a PASS;
    "CORRECTED (previous draft was incorrect)" is CORRECTED). A row counts as
    passed unless a verdict head is explicitly negative (default-deny:
    "HIGH", "✓", "CORRECTED" all count as passed). Every cell except the
    claim and the copy/usage columns is evidence, including the verdict
    cells, which often carry the sources ("✅ VERIFIED via Fanrecap"). A
    passed row that cites Fanrecap and names no independent source is flagged.
    """
    flagged, tables, rows_seen = [], 0, 0
    for header, rows in _tables(lines):
        tables += 1
        claim_col = next((k for k, c in enumerate(header) if _CLAIM_HEADER_RE.match(c)), 0)
        verdict_cols = [k for k, c in enumerate(header) if _VERDICT_HEADER_RE.search(c) and k != claim_col]
        skip_cols = {k for k, c in enumerate(header)
                     if _NOT_EVIDENCE_HEADER_RE.match(c) and k not in verdict_cols}
        for cells in rows:
            rows_seen += 1
            verdicts = [cells[k] for k in verdict_cols if k < len(cells)]
            if any(_NEGATIVE_VERDICT_RE.search(_verdict_head(v)) for v in verdicts):
                continue
            if verdicts and not any(v.strip() for v in verdicts):
                continue  # no verdict written yet: not a pass
            evidence = [c for k, c in enumerate(cells) if k != claim_col and k not in skip_cols]
            blob = ' ; '.join(evidence)
            if not is_fanrecap(blob):
                continue
            if not independent_sources(blob):
                flagged.append(cells[claim_col] if claim_col < len(cells) else cells[0])
    return flagged, tables, rows_seen


def fanrecap_only_rows(text):
    """Claims marked passed whose only named source is Fanrecap."""
    return scan_fanrecap_log(str(text or '').splitlines())[0]


def check_fanrecap_log(path, out=print):
    """CLI body. 0 when no row is flagged; 2 when one is, the file is missing,
    or it has no table to check."""
    try:
        with open(path, encoding='utf-8') as fh:
            flagged, tables, rows = scan_fanrecap_log(line.rstrip('\n') for line in fh)
    except OSError as exc:
        out(f'FANRECAP CHECK: could not read {path} ({exc}). Do not mark the fact-check PASS.')
        return 2
    if tables == 0:
        out(f'FANRECAP CHECK: no claim table found in {path}; nothing was checked. '
            'Do not mark the fact-check PASS until it has one.')
        return 2
    for claim in flagged:
        out(f'FANRECAP ONLY (d465, discovery only): "{claim}" needs a source other than Fanrecap. '
            'Do not mark it PASS.')
    if not flagged:
        out(f'FANRECAP CHECK: {rows} row(s) in {tables} table(s) checked; '
            'no passed claim relies on Fanrecap alone.')
    return 2 if flagged else 0


if __name__ == '__main__':
    import sys
    if len(sys.argv) == 3 and sys.argv[1] == '--check-fanrecap':
        sys.exit(check_fanrecap_log(sys.argv[2]))
    print('usage: story_sources.py --check-fanrecap <06-fact-check-log.md>')
    sys.exit(2)
