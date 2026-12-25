# soccer-model-jpn

Club ratings, match odds and season forecasts for Japanese football: J1, J2, J3, the JFL, the Emperor's Cup and the League Cup.
Everything is rebuilt automatically whenever a result is added.

- **[Latest report](output/japan/README.md)**: odds for the next matches, tables and outrights (also as
  [Excel](output/japan/report.xlsx))
- **[How accurate is it?](docs/ACCURACY.md)** Calibration, and how far it is behind bookmakers
- **[How it works](docs/PIPELINE.md)**, step by step in plain language
- **[What was tested](docs/TESTS.md)**, including what didn't work

Each run rates every club from its past results, turns the rating gaps into home/draw/away and over/under odds, and plays the rest
of each competition 20,000 times.

> **Not betting advice.** This is a statistical hobby project that sees only results. Bookmakers forecast J1 and J2 better, so a
> difference from their odds is not a sign of value.

## Data

- **Results** since 2014 are in `data/japan/results.csv`. In December 2026 every score was traced to at least one of the sources
  below, and the file was checked against official records.
- **Fixtures, cup draws and competition rules** are entered by hand.
- **Bookmaker odds** are used only to measure accuracy and in a [comparison run](docs/PIPELINE.md#9-the-comparison-run-with-bookmakers).
  The J1 odds come from [football-data.co.uk](https://www.football-data.co.uk/). The others aren't in this repository.

**Sources of the results**

- [Football data by 5DollarFootballAPI](https://5dollarfootballapi.com)
- [RSSF](https://www.rsssf.org/tablesj/japchamp.html), Japan 2014 to 2025, by Andrei Balitskiy
- Wikipedia, season and cup pages for Japanese football ([English](https://en.wikipedia.org/) and
  [Japanese](https://ja.wikipedia.org/)), [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/)
- Own entries, for matches since September 2025

Found a wrong score or a bug, or have a question? Please open an issue.

## Run it yourself

The automatic runs use Python 3.12:

```bash
pip install -r requirements.txt
python -m soccermodel update japan    # well under a minute after the first run; writes output/japan/
```

| Command | What it does |
|---|---|
| `python -m soccermodel check japan` | only checks the data |
| `python -m soccermodel update japan --sims 2000` | quicker, rougher run |
| `python -m soccermodel shadow japan` | after `update`: compares with plain Elo ratings, in `output/japan/shadow/` |
| `python -m soccermodel odds-shadow japan --download` | after `update`: the comparison run with bookmakers. J2 and the cups need an API key in `FDFA_KEY` |
| `python -m pytest tests` | runs the tests (`pip install pytest` first) |

## Layout

```
data/japan/               config.yaml, results.csv, initial_elo.csv, penalties.csv, fixtures/, cups/, odds/
output/japan/             generated: report, ratings and tables as CSV
output/japan/odds_shadow/ generated: comparison run with bookmakers
soccermodel/              the model
docs/                     how it works, accuracy, tests
tests/                    automatic checks of the code and the data
tools/                    backtests, accuracy page, one-off import from old Excel files
.github/workflows/        the automatic runs
```

## Keeping it up to date

**After a matchday**

1. Enter the scores, in either place:
   - as a new row in `data/japan/results.csv` (labels `J1 League`, `J2 League`, `J3 League`, `JFL`, `Emperor Cup SF`, `League Cup QF`, …); or
   - in `hg,ag` of the match's row in `data/japan/fixtures/<league>_2026-27.csv` or `data/japan/cups/<cup>_2026-27.csv`.
2. Push, or edit the file on github.com. GitHub Actions checks the data, runs the model and commits the new `output/`. If
   something looks wrong, the run stops with a message that names the match ([what is checked](docs/PIPELINE.md#1-read-and-check-the-data)).

**Matches decided after 90 minutes.** `hg,ag` hold the final score including extra time, and `hg_90,ag_90` the score after 90 minutes. If a tie
is won on penalties, give the winner one extra goal in `hg/ag`:

| Match | hg | ag | hg_90 | ag_90 |
|---|---|---|---|---|
| 2–1 after 90 minutes | 2 | 1 | 2 | 1 |
| 1–1, then 2–1 in extra time | 2 | 1 | 1 | 1 |
| 1–1, still 1–1 after extra time, home side wins on penalties | 2 | 1 | 1 | 1 |

In the fixture and cup files, `hg_90,ag_90` can stay empty when they equal the final score.

**Now and then**

| When | What |
|---|---|
| Match rescheduled | Change its date in the fixtures file. |
| Cup draw | Add the ties to `data/japan/cups/<cup>_2026-27.csv` (`round,tie,leg,date,home,away`). Later rounds may refer to winners, such as `W:QF-3`. Rounds without rows are drawn at random in each simulation. |
| Cup tie on neutral ground | Add `neutral: true` to its round in the config. |
| Club spelled two ways | Add it under `aliases:` in the config. |
| New club | Add it with a starting rating to `data/japan/initial_elo.csv`. |
| Shoot-out data | Update the success rates in `data/japan/penalties.csv`. |
| New season | Add the new fixture files, and update `season`, `leagues` and `cups` in the config. A new league label also needs its division under `hierarchical.tiers`. If a cup has group matches that can end level, list their labels in that cup's `draws_allowed`. |
| Model changed, or a few times a season | `python tools/accuracy.py japan --odds <private odds file>` rewrites `docs/ACCURACY.md`. Without `--odds` only J1 is compared with bookmakers. |

## License

The code and documentation are under the [Apache License 2.0](LICENSE). The match data in `data/` is **not** licensed for reuse, and
material from the sources above stays under their own terms: see [NOTICE](NOTICE).
