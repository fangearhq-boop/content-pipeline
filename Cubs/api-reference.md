# External Sources Reference

## Official schedule, ballpark, and box score (required)

These three facts do not come from news sites, even when two news sites agree.

| Fact | Source | Command / URL |
|------|--------|----------------|
| First pitch | Stats API `gameDate` (UTC) converted to `America/Chicago` | `python Cubs/mlb_schedule.py --date YYYY-MM-DD` |
| Ballpark | `venue.name` on that same game | same command |
| Score and player game line | Stats API box score | `https://statsapi.mlb.com/api/v1/game/{gamePk}/boxscore` (the script prints the gamePk) |

Not a source for any of the three: CBS, Yahoo, ESPN, Fox, local TV listings, team blogs. Those pages often repeat one national listing, including an Eastern clock with no zone. See the hard rule in `research-playbook.md`.

## Official roster, IL and rotation facts (required)

| Fact | Source | Command / URL |
|------|--------|----------------|
| Who is on the 40-man, and IL status | Stats API 40-man `roster[].status.code` (`A`, `D10`/`D15`/`D60` = IL, `RM` = minors) | `python Cubs/mlb_roster.py --date YYYY-MM-DD` |
| Latest IL placement / activation | Stats API transactions for that player, newest IL line, no date window | same command (`/api/v1/transactions?playerId=...`) |
| Established starters / starter count | 40-man pitchers with 5+ `gamesStarted` in the season and Active status (`A`); a roster fact, not health | same command |

Not a source for a roster count, a rotation list, or an injury/return claim: `story-history.md`, `pipeline-status.md`, an earlier brief, prior research, or memory. A cited article from this run can back what the feed cannot show (a return timeline, a diagnosis, health, a projection), but the HOLD clears only through a human-written `roster-clearances.json` entry. An offseason activation from the 60-day IL is routine. See the hard rule in `research-playbook.md`.

## Primary News Sources

| Source | URL Pattern | Best For |
|--------|------------|----------|
| MLB.com/Cubs | mlb.com/cubs | Official team news, roster moves, transactions |
| ESPN MLB | espn.com/mlb | Scores, standings, national analysis |
| Chicago Tribune Sports | chicagotribune.com/sports/cubs | Local beat reporting |
| Chicago Sun-Times | chicago.suntimes.com/cubs | Local Cubs coverage |
| NBC Sports Chicago | nbcsportschicago.com/mlb/chicago-cubs | Regional sports network |
| The Athletic Chicago | theathletic.com/mlb/chicago-cubs | In-depth analysis, features |
| Cubs Insider | cubsinsider.com | Fan site, rumors, analysis |
| Bleacher Nation | bleachernation.com | Cubs-focused blog, prospect coverage |
| Baseball Reference | baseball-reference.com | Stats, records, historical data |
| MLB Trade Rumors | mlbtraderumors.com | Transactions, free agency, rumors |

## Stats & Reference Sources

| Source | URL Pattern | Best For |
|--------|------------|----------|
| FanGraphs | fangraphs.com | Advanced stats (WAR, wRC+, FIP) |
| Baseball Savant | baseballsavant.mlb.com | Statcast data, spray charts, exit velo |
| Spotrac | spotrac.com/mlb/chicago-cubs | Contract details, payroll, cap info |

## Fan Sentiment & Community Sources

| Source | URL Pattern | Best For |
|--------|------------|----------|
| Bleed Cubbie Blue (SBN) | bleedcubbieblue.com | Daily roundups, fan reactions, community polls |
| Bleacher Nation | bleachernation.com/cubs | "Bullets" morning columns, fan-focused analysis |
| Cubs Insider | cubsinsider.com | Fan perspective, rumor reactions |
| r/CHICubs (Reddit) | reddit.com/r/CHICubs | Real-time fan discussion, game threads, sentiment |
| r/baseball | reddit.com/r/baseball | League-wide Cubs mentions, rival perspectives |
| North Side Baseball | northsidebaseball.com | Prospect talk, fan community |
| Cubs Related Podcast | cubsrelated.com | Episode recaps, interview summaries |
| Bleacher Nation Podcast | bleachernation.com/podcast | Fan-oriented analysis recaps |
| Under the Ivy Podcast | (search for latest episodes) | Deep-dive Cubs discussion |

> **Note on Reddit**: The `fetch-reddit-sentiment.py` script can pull top posts from r/CHICubs automatically. Run it before Step 1 to feed fan discussion into research. See usage below.

## Search Strategy

When researching daily Cubs content, run **8-10 web searches** across news AND fan sentiment:

### News Searches (4-6 searches)

1. **Breaking news**: "Chicago Cubs today" or "Cubs news [current date]"
2. **Game results**: "Cubs score last night" or "Cubs game recap" (during season)
3. **Roster/transactions**: "Cubs roster moves" or "Cubs trade rumors"
4. **Stats/standings**: "NL Central standings" or "Cubs stats leaders"
5. **Prospect/farm**: "Cubs prospects" or "Iowa Cubs" (AAA affiliate)
6. **Rival watch**: "Cardinals news" or "NL Central news" (for rivalry content)

### Fan Sentiment Searches (2-4 additional searches)

7. **Fan blog reactions**: "Bleed Cubbie Blue" or "site:bleedcubbieblue.com" — BCB daily roundups capture fan mood via polls and comment threads
8. **Community discussion**: "Bleacher Nation Cubs Bullets" — the daily "Bullets" column aggregates fan-relevant stories with community commentary
9. **Podcast recaps**: "Cubs podcast recap [current week]" or "Cubs Related podcast" — find what fans are discussing in long-form audio
10. **Reddit sentiment**: "site:reddit.com/r/CHICubs" or "r/CHICubs [topic]" — surfaces top upvoted fan takes (or use `fetch-reddit-sentiment.py` output)

### How to Use Fan Sentiment in Content

- **Tier 1 stories**: Check if fans are split or united — use consensus for bold takes, use splits for "hot take" threads
- **Humor/rivalry posts**: Mine fan reactions for authentic language, running jokes, and meme references
- **Bold takes**: If r/CHICubs is raging about a topic, that's your passionate tweet angle
- **Contrarian angles**: If everyone agrees on something, a well-reasoned counter-take drives engagement
- The 50/50 informative vs. bold/passionate/humor split should draw from fan energy for the bold half
