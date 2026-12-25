# How accurate is it? (Japan)

Matches from 2021 to 23 December 2026. Written by `tools/accuracy.py`.

Every match is priced only with results from before it. **The settings are another matter:** the rating settings were fitted on the seasons before 2026-27, and others (rating error, method for total goals) were tested on these same matches. So the long-run figures flatter the model somewhat; the 2026-27 rows are the fairer test, on fewer matches. Prices published before kick-off are logged and scored in the [comparison run](../output/japan/odds_shadow/README.md).

The spring 2026 special season (100 Year Vision League) counts in the ratings but isn't scored here.

## Match odds (1X2, 90 minutes)

Log loss measures forecast error: a match costs −ln(the chance given to what happened), so 50% costs 0.69 and 25% costs 1.39. Lower is better. ± is the standard error: a difference smaller than twice its ± could be luck. The reference gives every match the competition's average home, draw and away shares.

| Competition | Seasons | Matches | Model | Averages | Difference |
|---|---|---|---|---|---|
| J1 League | 2021 on | 1,951 | 1.053 | 1.085 | -2.9% ± 0.5 |
| J1 League | 2026-27 only | 199 | 1.030 | 1.076 | -4.3% ± 1.6 |
| J2 League | 2021 on | 2,377 | 1.057 | 1.090 | -3.0% ± 0.4 |
| J2 League | 2026-27 only | 219 | 1.046 | 1.074 | -2.6% ± 1.2 |
| J3 League | 2021 on | 1,880 | 1.051 | 1.075 | -2.2% ± 0.4 |
| J3 League | 2026-27 only | 218 | 1.036 | 1.060 | -2.3% ± 1.3 |
| JFL | 2021 on | 1,338 | 1.063 | 1.089 | -2.4% ± 0.6 |
| JFL | 2026-27 only | 136 | 1.119 | 1.105 | +1.3% ± 2.0 |
| Emperor's Cup | 2021 on | 521 | 0.897 | 0.977 | -8.2% ± 1.9 |
| Emperor's Cup | 2026-27 only | 84 | 0.821 | 0.937 | -12.4% ± 5.9 |
| League Cup | 2021 on | 410 | 1.027 | 1.099 | -6.6% ± 1.3 |
| League Cup | 2026-27 only | 60 | 0.948 | 1.092 | -13.2% ± 4.0 |

Clubs within a Japanese league are close in strength, so the averages are hard to beat by much. The cups often pair strong and weak clubs, which makes them easier to forecast.

When the model says 60%, does it happen 60% of the time? Home, draw and away together, all competitions:

| Forecast | Forecasts | Average forecast | Happened |
|---|---|---|---|
| 0–10% | 155 | 6.4% | 7.1% |
| 10–20% | 854 | 16.6% | 14.1% |
| 20–30% | 11,874 | 25.7% | 26.1% |
| 30–40% | 6,090 | 35.1% | 33.8% |
| 40–50% | 4,414 | 44.4% | 45.0% |
| 50–60% | 1,575 | 53.8% | 55.6% |
| 60–70% | 304 | 64.0% | 63.8% |
| 70–80% | 111 | 73.8% | 80.2% |

## Over/under 2.5 goals

Log loss against giving every match the league's average goals. **The edge is small:** goals are hard to predict.

| Competition | Seasons | Matches | Model | League average | Difference |
|---|---|---|---|---|---|
| J1 League | 2021 on | 1,951 | 0.689 | 0.692 | -0.4% ± 0.4 |
| J1 League | 2026-27 only | 199 | 0.703 | 0.697 | +0.8% ± 1.2 |
| J2 League | 2021 on | 2,377 | 0.684 | 0.690 | -0.9% ± 0.3 |
| J2 League | 2026-27 only | 219 | 0.684 | 0.698 | -2.0% ± 1.1 |
| J3 League | 2021 on | 1,880 | 0.686 | 0.692 | -0.9% ± 0.3 |
| J3 League | 2026-27 only | 218 | 0.680 | 0.696 | -2.3% ± 1.1 |
| JFL | 2021 on | 1,338 | 0.687 | 0.693 | -0.8% ± 0.4 |
| JFL | 2026-27 only | 136 | 0.697 | 0.695 | +0.3% ± 1.4 |

Chance of over 2.5, all leagues:

| Forecast | Forecasts | Average forecast | Happened |
|---|---|---|---|
| 30–40% | 865 | 37.4% | 38.6% |
| 40–50% | 4,459 | 45.5% | 45.3% |
| 50–60% | 2,119 | 53.3% | 52.8% |
| 60–70% | 101 | 62.3% | 57.4% |

## Season simulations

How often a club's points over the rest of the season fell inside the 80% range simulated at each stage (finished seasons). Lower than 80% means too confident. Points are whole numbers, so even perfect forecasts would score a little above 80%.

| League | 5% played | 25% played | 50% played | 75% played |
|---|---|---|---|---|
| J1 League | 82% | 81% | 84% | 79% |
| J2 League | 83% | 73% | 84% | 80% |
| J3 League | 87% | 85% | 80% | 82% |
| JFL | 81% | 76% | 81% | 79% |

The cups have too few ties a season to check their outrights this way.

## Against bookmakers

The last odds before kick-off, with the margin taken out. They also know line-ups, injuries and transfers, which this model doesn't. The last three columns are the average chance the model and the bookmaker gave the bookmaker's favourite, and how often it won.

| Competition | Closing odds | Matches with odds | Model behind by | Favourite: model | bookmaker | won |
|---|---|---|---|---|---|---|
| J1 League | average of bookmakers | 1,951 of 1,951 | 1.7% ± 0.4 | 44.7% | 47.2% | 46.1% |
| J2 League | Bet365 | 2,316 of 2,377 | 1.6% ± 0.3 | 42.4% | 46.1% | 46.6% |
| J3 League | Bet365 | 1,802 of 1,880 | 0.6% ± 0.4 | 44.5% | 46.0% | 46.2% |
| JFL | Bet365 | 988 of 1,338 | -0.1% ± 0.5 | 45.2% | 46.9% | 45.0% |
| Emperor's Cup | Bet365 | 249 of 521 | -0.4% ± 1.6 | 54.8% | 59.8% | 55.0% |
| League Cup | Bet365 | 400 of 410 | 2.8% ± 1.1 | 45.9% | 49.7% | 52.0% |

**Don't read a difference between these prices and the market as value.** The J1 odds come from [football-data.co.uk](https://www.football-data.co.uk/). The Bet365 odds aren't in this repository.
