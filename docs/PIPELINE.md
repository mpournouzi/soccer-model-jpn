# How the model works

This model turns football results into ratings, match odds and season forecasts for six Japanese competitions:

| Competition | Level | Format in 2026-27 |
|---|---|---|
| J1 League | 1 | 20 clubs, home and away |
| J2 League | 2 | 20 clubs, home and away |
| J3 League | 3 | 20 clubs, home and away |
| JFL (Japan Football League) | 4 | 16 clubs, home and away |
| Emperor's Cup | open to all levels | knockout, single matches |
| League Cup | J.League clubs | knockout; quarter-finals and semi-finals over two legs |

This page explains every step in the order it runs. You don't need to know the code. For how good the forecasts are, see
[ACCURACY.md](ACCURACY.md); for the tests behind each choice, see [TESTS.md](TESTS.md).

**Contents:** [In one minute](#in-one-minute) · [Terms](#terms-used-on-this-page) · [1 Data](#1-read-and-check-the-data) ·
[2 Averages](#2-measure-each-competition) · [3 Ratings](#3-rate-every-club) · [4 Match odds](#4-price-the-next-matches) ·
[5 Goals](#5-expected-goals-and-overunder) · [6 Margin](#6-turn-probabilities-into-odds) · [7 Season](#7-simulate-the-season) ·
[8 Cups](#8-simulate-the-cups) · [9 Comparison run](#9-the-comparison-run-with-bookmakers) · [Settings](#settings) ·
[Limits](#known-limits)

## In one minute

```mermaid
flowchart TD
    A[Results, fixtures, settings] --> B[Competition averages<br/>home advantage, draws, goals]
    B --> C[Club ratings]
    B --> E
    C --> E[Match probabilities<br/>1X2 and goals]
    E --> F[Match odds]
    E --> H[20,000 simulated seasons]
    E --> I[20,000 simulated cups]
    F --> R[Report]
    H --> R
    I --> R
```

1. Every club has a **rating**. It goes up after good results and down after bad ones.
2. The rating gap between two clubs, plus home advantage, gives the chances of a home win, draw and away win.
3. The same gap gives the expected goals, and from those the over/under 2.5 odds.
4. The rest of the season is played out 20,000 times on a computer. If a club wins the league in 6,000 of them, its chance
   is 30%.

Every run starts again from the first result in the data (February 2014), so a corrected score reaches everything. Only slow
lookup tables are kept between runs.

## Terms used on this page

| Term | Meaning |
|---|---|
| **1X2** | Home win (1), draw (X), away win (2), after 90 minutes |
| **Elo points** | The unit of the ratings. 100 points more means about 64% of the points on offer, counting a draw as half a win |
| **Home advantage** | How many Elo points playing at home is worth, 15 to 41 in the leagues |
| **Expected goals** | The average number of goals the model expects a side to score. It isn't the shot-based statistic often called xG |
| **Poisson distribution** | The standard way to turn an average number of goals into the chance of 0, 1, 2, … goals. With an average of 1.5: 22%, 33%, 25%, … |
| **Log loss** | The score used to compare forecasts. It punishes confident mistakes; lower is better |
| **Standard deviation (sd)** | The typical size of an error. About two thirds of errors are smaller than one sd |
| **Fitted** | Chosen by the computer as the value that best explains past results |
| **Outright** | A market on a whole competition, such as winner or relegation |

Settings written `like.this` are in [`data/japan/config.yaml`](../data/japan/config.yaml). File names in brackets are in
`soccermodel/`.

---

## 1. Read and check the data
*(`data.py`)*

| File in `data/japan/` | Contents |
|---|---|
| `results.csv` | Every result since 2014: competition, season, date, clubs, final score (`hg`, `ag`) and 90-minute score (`hg_90`, `ag_90`) |
| `fixtures/`, `cups/` | This season's matches. A score typed in here counts as a result |
| `initial_elo.csv` | Each club's starting rating |
| `penalties.csv` | How often clubs score their penalties |
| `config.yaml` | All settings and competition rules |

The two scores differ only when a match went past 90 minutes. The final score includes extra time, and a club that wins on
penalties is stored as winning by one goal. The 90-minute score stays level. An exception: the shoot-outs of the spring 2026
league groups are stored as draws.

The run stops with a message if something can't be right:

- a club name that isn't in `initial_elo.csv` (it suggests the closest match), or a club listed there twice;
- an unknown competition label, or swapped columns;
- a date outside its season or in the future;
- a club playing twice on one day;
- a score or date that can't be read, or only half a score;
- a league result that isn't in the fixture list: entered twice, home and away swapped, or the wrong competition;
- a cup result that doesn't belong to a drawn tie;
- a cup tie that finished level with nobody going through;
- a final score that differs from a 90-minute score that wasn't level (except in two-legged ties);
- two different scores for one match, in `results.csv` and in its fixture file.

Competition labels: `J1 League`, `J2 League`, `J3 League` and `JFL`; `J1/J2`, `J2/J3`, `J3/JFL` and `JFL/JRL` for play-offs between
divisions; `Emperor Cup …` and `League Cup …`, one per round; `Super Cup`; and `J1 100 Year Vision` and `J2/3 100 Year Vision` for
the special season in spring 2026, when Japan moved from a calendar-year season to one from August to June. Promotion play-offs between
clubs of one division carry that division's label. They count in the ratings but not in the league table.

## 2. Measure each competition
*(`params.py`)*

Three averages are taken from each competition's own 90-minute scores, over all seasons: **home advantage**, **draw rate** and
**goals per match**.

```
home advantage = 400 · log10(home wins / away wins)
```

If home sides win 1.5 times as often as away sides, that is worth 70 Elo points. Home advantage in Japan is small: about 31 points in J1,
25 in J2, 41 in J3 and 15 in the JFL. This season's values are at the top of each section of the
[report](../output/japan/README.md).

The formula works when home and away sides are equally strong on average, as in a league. In cups they aren't, so the cups have
their own method ([step 8](#pricing-cup-matches)).

## 3. Rate every club
*(`hierarchical.py`, `elo.py`)*

### The basic idea: Elo

Before each match, the rating gap gives the share of the points the home side should take:

```
expected = 1 / (1 + 10^(−(home rating + home advantage − away rating) / 400))
```

After the match, the ratings move by how much the result differed from that:

```
change = K · G · (actual − expected)            actual = 1 win, ½ draw, 0 defeat
```

- **K** sets the speed. It is 20 for a J1 club in a league match. Early cup rounds count two thirds of a league match, and finals a third more.
- **G** makes big wins count more. It is the square root of the winning margin, divided by its expected value for a
  favourite of that size, so a favourite isn't rewarded for a margin everybody expected. This is the method of
  [clubelo.com](http://clubelo.com/).

The final score is used here, including extra time and the goal added for winning on penalties.

### The refinement: how sure are we?

Plain Elo moves every club at the same speed. J1 clubs are rated that way. In the lower divisions the model gives every club two
numbers: a rating and an **uncertainty**.

- A club with high uncertainty moves a lot after each match. Every match lowers the uncertainty.
- Each summer raises it again a little.
- A new club starts with a large uncertainty, so it finds its level quickly.
- A club returning after years away gets the uncertainty of all the summers it missed, up to that of a new club.

### Keeping the divisions apart

League matches only show who is better *within* a division. So a rating has two parts:

```
rating = level of the division + the club's own difference from that level
```

League matches change only the second part. Matches between divisions, in cups and play-offs, also move the levels. When the season
changes, promoted and relegated clubs take their strength with them, and each level becomes the average of its new members.

Clubs that play only in the cup, such as university and regional sides, have a rating and an uncertainty of their own, without a division.

<details>
<summary>The formulas</summary>

This is a simplified Kalman filter ([Szczecinski and Tihon, 2023](https://doi.org/10.1515/jqas-2021-0061)). `v` is a club's variance
(its uncertainty squared) and `P` a division level's. `K` is the competition's value in the config: 30 for leagues, 20 for early cup rounds, 40
for finals.

```
c = 400 / ln 10        w = K / 30        I = expected · (1 − expected) / c²

surprise   = w · G · (actual − expected) / c / (1 + w · (v_home + v_away + P_home + P_away) · I)
home club += v_home · surprise                away club −= v_away · surprise
v_home     = v_home · (1 − w · v_home · I / (1 + …)) + drift²
```

- `P` counts only when the clubs are from different divisions; the levels then move by `P · surprise`.
- After every match a division's club differences are re-centred on zero, so a division can't gain points from nowhere.
- J1 clubs add nothing to the denominator. In league matches they move by exactly `top_k · w · G · (actual − expected)`; against another
  division it is close to that, not exact.
- A relegated J1 club starts with an uncertainty of 59 points, plus that of the summer and of changing division.
- In spring 2026, J2 and J3 clubs played in mixed groups. They count there as members of the division they play in now.

The settings are under `hierarchical`, in Elo points:

| Setting | Value | Meaning |
|---|---|---|
| `top_k` | 20 | speed of J1 clubs, in all their matches |
| `q_low` | 9 | uncertainty added per match in the lower divisions, so learning never stops |
| `s_low` | 39 | uncertainty added each summer in the lower divisions |
| `rho` | 0.1 | each summer a rating moves 10% of the way back to its division's level |
| `up`, `down` | 7.5, −1.9 | points gained on promotion, and points lost on relegation (negative: a small gain), per division |
| `move` | 0.6 | extra uncertainty after changing division |
| `new`, `new_sd` | 3, 229 | a new club's start, relative to its value in `initial_elo.csv`, and its uncertainty |
| `init_sd` | 264 | uncertainty of every club in the first season of the data |
| `p_init`, `p_summer` | 16, 23 | uncertainty of a division's level at the start, and what each summer adds |

Apart from `top_k`, which was chosen by testing, they were fitted on all league and cup results before this season. They aren't refitted on each run.

G needs the expected winning margin of a favourite. It comes from two Poisson goal rates that add up to the competition's goals per match
and give the home side its expected share of the points (`elo.lambda_match: expected_score`).

</details>

## 4. Price the next matches
*(`poisson.py`, `goals.py`)*

```
d = home rating − away rating + home advantage

home : draw : away  =  θ : ν·√θ : 1            θ = 10^(d / 400)
```

This is the Davidson model, an extension of Elo with a draw. ν ("nu") sets how common draws are. Draws are most likely between
equal sides. ν is set so that the average forecast over the league's past matches equals its real draw rate.

**Example.** J1, home side rated 1450, away side 1400, home advantage 31, ν = 0.70:
d = 50 + 31 = 81. That gives 46% home, 25% draw, 29% away, or odds of 2.05, 3.60 and 3.20 after margin.

## 5. Expected goals and over/under
*(`goals.py`)*

**Total goals.** Three things decide how many goals to expect in a league match:

```
total = league average · exp(level + gap · |d| / 100) · (home tilt · away tilt)^tilt
```

- the **league average** from step 2;
- the **rating gap**, `|d|`: the size of `d` from step 4, whichever side is stronger. One-sided matches have a few more goals, about 1 to
  4% per 100 points;
- each club's **tilt**: whether its matches have more goals (above 1) or fewer (below 1) than average. After each match a
  tilt moves 4% of the way towards what just happened, allowing for the opponent's own tilt. Only about half of a tilt counts in
  the forecast, because part of it is luck.

`level`, `gap` and `tilt` are fitted for each league on every run.

**Who scores them.** The total is split between the sides so that the goals agree with the 1X2 odds: the chance of a home win minus
the chance of an away win is the same both ways.

**Over/under 2.5.** With the two sides' goals treated as independent Poisson counts, the chance of three or more goals follows
from the total.

**Cups** use a simpler rule: `total = cup average · home tilt · away tilt`, with tilts that move 2% per match. The split between the sides
gives the same chance of a home win as the 1X2 odds.

## 6. Turn probabilities into odds
*(`odds.py`)*

Fair odds are 1 / probability. A bookmaker's margin is then added so that the implied probabilities sum to about 108%:

```
odds = (1 / probability)^k            k = log(n / 1.08) / log(n)          n = number of outcomes
```

This takes more from outsiders than from favourites, as bookmakers do:

| Probability | Fair odds | With margin (1X2), before rounding |
|---|---|---|
| 60% | 1.67 | 1.61 |
| 24% | 4.17 | 3.77 |
| 16% | 6.25 | 5.50 |

The 8% is exact when all outcomes are equally likely. The clearer the favourite, the smaller the total margin: 6.9% in this
example. Prices are then rounded to those bookmakers normally show. Outrights are priced as Yes/No pairs.

## 7. Simulate the season
*(`league.py`)*

The rest of each league is played out 20,000 times:

1. Start from the current table.
2. Draw a result for each remaining match from its probabilities, then a score that fits that result.
3. Rank the clubs on points, goal difference and goals scored. If they are still level, the order is random.
4. Count how often each club finishes in each position. "Top 3" is the share of seasons in which it finished 1st to 3rd.

### Allowing for wrong ratings

A rating is an estimate, and clubs get better or worse during a season. If every simulated season trusted today's ratings
completely, the forecasts would be too confident. So in each simulated season every club gets a random error added to its
rating, the same for all its matches that season. The typical size (sd) for a full season is:

| J1 | J2 | J3 | JFL |
|---|---|---|---|
| 60 points | 80 points | 100 points | 80 points |

It shrinks as the season runs out, with the square root of the share left to play. The odds of single matches don't use it.
[ACCURACY.md](ACCURACY.md#season-simulations) shows how often clubs then finished inside their 80% range.

### Markets

| League | Markets |
|---|---|
| J1 | winner, top 3, relegation (bottom 3) |
| J2 | winner, top 2 (promoted), top 6 (promotion or play-offs), relegation (bottom 3) |
| J3 | winner, top 2 (promoted), top 6 (promotion or play-offs), bottom 2 |
| JFL | winner, top 4, bottom 2 |

The play-offs themselves aren't simulated.

## 8. Simulate the cups
*(`cup.py`, `params.py`)*

### Pricing cup matches

Cup matches use the method of step 4 with their own home advantage, draw rate and goals per match.

Strong clubs often host weak ones in the early rounds of the Emperor's Cup, so its home wins say more about strength than about
playing at home. The simple formula of step 2 would give a home advantage of 165 points there. Fitted together with the rating gaps, it is 26.

1. Each cup is split into early and late rounds. The Emperor's Cup's late rounds start with the last 16; the League Cup's with
   the play-off round before the quarter-finals. This season that round was a single match and is priced with the early values.
2. Home advantage and draw rate are fitted for each part, allowing for the rating gaps. Goals per match is the plain average.
3. Because there are few cup matches, each value is blended with the average of J1, J2 and J3, which counts as 300 matches.

| Late rounds | Home advantage | Goals per match |
|---|---|---|
| Emperor's Cup | 37 | 2.55 |
| League Cup | 57 | 2.68 |

The finals and this season's Emperor's Cup semi-finals are on neutral ground, with no home advantage. The current values are in
[cup_params.csv](../output/japan/cup_params.csv).

### Playing out the bracket

Results already played are used as they are; the rest is played out 20,000 times.

- **Pairings** come from the draw file. Rounds not drawn yet are drawn at random in each simulation.
- **Seeded clubs** can enter in a later round. This season four clubs joined the League Cup in the quarter-finals.
- **Two-legged ties** are decided on total goals.
- **Extra time** follows a level tie. It is a third of a match: a third of each side's expected goals.
- **Penalties.** Each side takes five kicks at its own success rate from `penalties.csv`, then sudden death. Clubs not in the
  file score 77%.
- **Rating error.** As in the leagues, every club gets one random error per simulated cup. Its size comes from the club's own
  league and how much of that season is left. Clubs from outside the four leagues get none.

## 9. The comparison run with bookmakers
*(`odds_shadow.py`)*

After each update, the J1, J2 and cup odds are also priced a second way: corrected by what bookmakers thought of each club in its earlier
matches. The result is only a comparison, in [output/japan/odds_shadow](../output/japan/odds_shadow/README.md). **The published
odds don't use it.**

1. For every past league match, the *gap* is how much more the bookmakers' last odds favoured the home side than the model did,
   measured as ln(home chance / away chance).
2. Each club carries a running score of these gaps. If a new gap differs from what the two scores predict, both clubs move by
   30% of the difference, in opposite directions. A score is dropped after a year without odds.
3. A new price is moved towards the club with the higher score. How far was fitted on past seasons.

The J1 odds are the average closing odds of [football-data.co.uk](https://www.football-data.co.uk/), kept in `data/japan/odds/JPN.csv`.
Those of the other leagues are Bet365's, from a paid service that doesn't allow republishing them, so only the clubs' scores are kept.

---

## Settings

Everything is in [`data/japan/config.yaml`](../data/japan/config.yaml), with a comment next to each setting. Those that change
the odds most:

| Setting | Value | What it does |
|---|---|---|
| `elo.engine` | `hierarchical` | Rating method of step 3; `elo` = plain Elo for every division |
| `hierarchical.top_k` | 20 | Speed of the J1 ratings |
| `prediction_params.method` | `history` | Averages over all seasons; `shrink` = more weight on this season |
| `prediction_params.draw_model` | `calibrated` | Average forecast draws equal real ones; `league_rate` = simpler, too few draws |
| `total_goals` | `fitted`, 0.04 | Method for total goals in the leagues, and how fast tilts move |
| `cup_params.method` | `anchored`, 300 | Cup values of step 8; `first_round` = the plain averages of one round |
| `penalties.method` | `skill` | Shoot-outs from `penalties.csv`; `coin` = 50/50 |
| `simulation.rating_error` | 60 / 80 / 100 / 80 | Rating error in the simulations, by league |
| `simulation.cup_rating_error` | `true` | The same in the cups |
| `margins` | 1.08 | Margin on 1X2, over/under and outrights |

The engine can do more than Japan uses, for other formats: league tables that split into play-off groups, regional groups, a cup league phase,
a different scale for the rating gap (`prediction_params.scale`), home advantage from recent matches (`hfa_halflife`) and
weaker ratings for clubs with nothing left to play for (`stakes`). [TESTS.md](TESTS.md) says why the last three are off.

## Known limits

- **No team news.** The model sees only results. It knows nothing of injuries, line-ups, transfers or clubs resting players for the cup.
- **Strong clubs in the early cup rounds.** J1 clubs hosting lower-level sides do a little worse than their ratings suggest (82% of the points instead of 85%), perhaps because
  they rest players.
- **Draws.** Very even matches end level a little more often than forecast, and matches with a gap above 100 points a little less often.
- **The gaps between divisions** are learnt from few matches, only cups and play-offs. League odds don't depend on them.
- **Ties in the table** after goals scored are broken at random, not by the league's further rules.
- **Ratings don't react inside a simulation.** A club that wins its simulated matches doesn't get stronger.
