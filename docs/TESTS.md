# What was tested

Each choice in the model was compared with alternatives on past matches. This page lists the results, including ideas that didn't
work, so nobody needs to try them again. [PIPELINE.md](PIPELINE.md) explains the model itself.

## How to read the numbers

- **Method.** Each match is forecast only from earlier matches, as if on the day before it.
- **Score.** The change in log loss, a measure of forecast error. **Negative is better.** For scale: in the leagues the model beats
  a plain average by about 2 to 3%, and bookmakers beat the model by up to about 2%. A change of 0.2% is therefore worth having.
- **±** is the standard error, treating every match as independent. A result smaller than twice its ± could be luck.
- **A caution.** Many ideas were tried on the same matches, so the gains listed are probably a little optimistic. Where it says
  *earlier seasons only*, the setting was chosen without seeing the seasons it was scored on, which avoids most of that.
- **A small leak.** The ratings use home advantage and goal averages from the whole history, so old matches are rated with a
  little knowledge of later ones.

Figures come from the time each test was made, on the model as it then was. Rerunning a test gives slightly different ones.

## Ratings

| Question | Result | Decision |
|---|---|---|
| Do division levels and a club's uncertainty beat plain Elo? *(earlier seasons only, 2022 to 2026-27)* | Cups **−1.34%** ±0.63 (888 matches); leagues −0.09% ±0.07: J1 +0.08%, J2 −0.15%, J3 +0.04%, JFL −0.41% ±0.23 | Yes, with J1 on plain Elo |
| J1 speed: K from 10 to 40 instead of 30, refitting the rest *(earlier seasons only)* | 20 is best: J1 **−0.23%** ±0.10, all leagues −0.07% ±0.03, cups +0.07% ±0.10 | 20 |
| The slower K in J1 league matches only, not in cups? | Cups +0.14% | No, everywhere |
| Fit the goal weight so that expected goals match the expected points, not the chance of winning? | −0.005%; ratings move about 1 point | Yes, because it's consistent |
| Emperor's Cup early rounds: update ratings with a home advantage of 10, not 161 (the plain formula)? | Leagues −0.02% ±0.01, early cup rounds +0.11% ±0.09 | Yes. Now 23, the value fitted on the current ratings, which wasn't tested separately |

How well the divisions are placed against each other, measured by the higher division's cup results minus its expected ones (0 is perfect; positive
means it did better than rated):

| Matches | Plain Elo | Used |
|---|---|---|
| J1 v J2 | +0.013 | +0.036 |
| J1 v J3 | −0.016 | +0.041 |
| J2 v J3 | −0.163 | −0.110 |
| J3 v JFL (13 ties) | −0.301 | −0.249 |

Clubs just promoted into J3 were rated too low in their first 10 matches by plain Elo (+0.108) and less so now (+0.052).

## Home advantage and draws

| Question | Result | Decision |
|---|---|---|
| Blend this season's home advantage, draws and goals with history? | Earlier seasons counting as 50 matches +0.18%, 150 +0.03%, 300 −0.01%, 600 −0.02% | No |
| Count recent matches more in the home advantage? | No difference | No |
| Fit home advantage together with the rating gaps in the leagues? | Between −0.01% and +0.02% in every league | No |
| Set the draw parameter so that average forecast draws match real ones? | **−0.07%**; forecast draws 25.5% instead of 24.4% (real: 26.0%) | Yes |
| The same, fitted on the last three years only? | −0.03% | No, all years |

Why this season says so little about home advantage: the methods were also compared on how well they predict it for the *rest* of a season, in 30
league seasons since 2019.

| Method | Typical error, home advantage (Elo points) | Typical error, draw rate (percentage points) |
|---|---|---|
| All history (used) | 28.2 | 3.98 |
| This season only | 56.0 | 5.92 |
| Blend, history counting as 50 / 150 / 300 / 600 matches | 35.0 / 30.0 / 28.5 / 28.1 | 4.35 / 4.03 / 3.96 / 3.95 |

A full season of 380 matches measures home advantage only to about ±21 points. The real changes between seasons are smaller, about ±12.

## Match odds

| Question | Result, 2021 on | Decision |
|---|---|---|
| Should a rating gap count more (scale below 400) or less? | J1 350: −0.05% ±0.07. J2 350: −0.10% ±0.05. J3 350: 0.00% ±0.06. JFL 450: −0.03% ±0.07. The best value changes from season to season | 400 everywhere |
| Blend in a second model of attack and defence, fitted on recent goals? *(earlier seasons only)* | J1 −0.13% ±0.25, J2 +0.23% ±0.20, J3 +0.66% ±0.14, JFL +0.03% ±0.14 | No |
| Do clubs with nothing to play for do worse? | No effect found | No adjustment |

## Goals

Over/under 2.5, change in log loss from 2021 on. The first two columns compare with giving every match the league's average goals; the last
compares the two methods directly:

| League | Average × both clubs' tilts | Rating gap added, tilts counted in part (used) | Used against the first |
|---|---|---|---|
| J1 | +0.2% ±0.7 | **−0.4%** ±0.5 | **−0.62%** ±0.27 |
| J2 | −0.5% ±0.5 | **−0.9%** ±0.4 | −0.40% ±0.31 |
| J3 | −0.8% ±0.6 | **−0.9%** ±0.3 | −0.13% ±0.34 |
| JFL | −0.8% ±0.7 | **−0.8%** ±0.4 | +0.01% ±0.38 |
| All | −0.5% ±0.3 | **−0.8%** ±0.2 | **−0.32%** ±0.16 |

In the cups the same change gave no clear gain (Emperor's Cup −0.7% ±1.1, League Cup +1.2% ±1.2, from 2018 on), so they keep the first method.

## Simulations

**Leagues.** How often a club's points over the rest of the season fell inside the simulated 80% range, starting at 5, 25, 50 and 75% of the
season (2021 to 2025). The target is a little above 80%, because points are whole numbers. "Points error" is the change in the average error of the points
forecast (CRPS) from adding the rating error.

| League | Rating error | Trusting the ratings completely | With rating error (used) | Points error, 2016 to 2020 | 2021 to 2025 |
|---|---|---|---|---|---|
| J1 | 60 | 68 / 72 / 82 / 75% | 83 / 83 / 83 / 81% | −1.3% | −0.4% |
| J2 | 80 | 64 / 58 / 75 / 78% | 86 / 73 / 81 / 78% | −1.1% | −1.6% |
| J3 | 100 | 57 / 58 / 66 / 77% | 85 / 83 / 80 / 84% | −1.9% | −2.1% |
| JFL | 80 | 64 / 72 / 76 / 78% | 81 / 78 / 82 / 79% | −0.2% | −0.9% |

J1 would have done slightly better with 80 up to 2020, but worse since, so it has the lower value.

**Cups.** Twenty-two past cups were replayed from the quarter-finals, with later rounds drawn at random. The winner was forecast about as well with a
rating error of 80 as without (log loss 2.01 against 2.02). That is too few cups to prove anything. It is used because it follows from how the leagues
behave, and it does no harm.

## Correcting the odds with bookmakers' past odds

The comparison run ([step 9](PIPELINE.md#9-the-comparison-run-with-bookmakers)), tested on 2019 to 2026-27 *(earlier seasons only)*:

| Matches | Change against the published method |
|---|---|
| J1 | **−0.77%** ±0.15 |
| J2 | **−0.91%** ±0.24, better in 7 of 8 seasons |
| Cups | **−0.48%** ±0.08, better in 8 of 8 seasons |
| J3 | −0.2% |
| JFL | none: the bookmakers were no better than the model |

- Speeds from 0.2 to 0.4 do equally well; 0.3 is used.
- Dropping a club's score after 60 to 200 days without odds made J1 0.1 to 0.2% worse, so it is kept for a year.
- It isn't part of the published odds. Its forecasts are saved before each match and [scored](../output/japan/odds_shadow/README.md) as results come in.

## Rerun the tests

```bash
python tools/backtest.py japan scale         # how much a rating gap counts
python tools/backtest.py japan totals        # over/under 2.5
python tools/backtest.py japan simulation    # rating error in the season simulations
python tools/accuracy.py japan               # rewrites ACCURACY.md
```

The other comparisons were one-off checks and have no command.
