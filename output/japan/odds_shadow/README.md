# Odds shadow: live prices corrected by past closing odds

Run 2026-12-09 16:55 UTC. Live engine `hierarchical`; nothing here changes the published outputs one folder up.

States from 16818 league matches with closing odds (step k 0.3; a state unchanged for 365 days counts as 0). Tilts, fitted offline:

| target | a (live logit) | b (state difference) |
|---|---|---|
| j1 | 0.038 | 0.916 |
| j2 | 0.147 | 0.921 |
| emperors_cup | 0.035 | 0.803 |
| league_cup | 0.035 | 0.803 |

## Score so far

Each side's last price before kick-off, 1X2 log loss on 90-minute results (negative change = shadow better; logging started with the first run).

| competition | matches | live | shadow | change % | se % | market |
|---|---|---|---|---|---|---|
| all | 69 | 1.05455 | 1.04828 | -0.59 | 1.45 |  |
| emperors_cup | 8 | 0.98954 | 0.98951 | -0.0 | 4.7 |  |
| j1 | 32 | 1.14029 | 1.14624 | 0.52 | 1.78 |  |
| j2 | 29 | 0.97786 | 0.95639 | -2.2 | 2.67 |  |
| with free closing odds | 32 | 1.14029 | 1.14624 |  |  | 1.1314 |

## Club states

Positive: the closing market has rated the club above the model in its recent matches (logit; `elo_points` is the same in Elo points). Clubs with a shadowed fixture to come.

| team | state | elo_points | last_odds |
|---|---|---|---|
| Tokyo | 0.709 | 123 | 2026-12-04 |
| Kashiwa Reysol | 0.464 | 81 | 2026-12-06 |
| Sagan Tosu | 0.42 | 73 | 2026-12-05 |
| Kawasaki Frontale | 0.396 | 69 | 2026-12-04 |
| Nagoya Grampus | 0.351 | 61 | 2026-12-05 |
| Sanfrecce Hiroshima | 0.345 | 60 | 2026-12-06 |
| JEF United | 0.331 | 58 | 2026-12-05 |
| Urawa Reds | 0.308 | 54 | 2026-12-05 |
| Avispa Fukuoka | 0.298 | 52 | 2026-12-06 |
| Vegalta Sendai | 0.292 | 51 | 2026-12-06 |
| Gamba Osaka | 0.28 | 49 | 2026-12-06 |
| Vanraure Hachinohe | 0.189 | 33 | 2026-12-05 |
| Jubilo Iwata | 0.17 | 30 | 2026-12-05 |
| Kashima Antlers | 0.168 | 29 | 2026-12-05 |
| Iwaki | 0.157 | 27 | 2026-12-06 |
| Shimizu S-Pulse | 0.129 | 22 | 2026-12-05 |
| Tegevajaro Miyazaki | 0.099 | 17 | 2026-12-05 |
| Vissel Kobe | 0.08 | 14 | 2026-12-06 |
| Machida Zelvia | 0.072 | 13 | 2026-12-06 |
| Omiya Ardija | 0.037 | 6 | 2026-12-06 |
| Mito Hollyhock | 0.018 | 3 | 2026-12-05 |
| Fagiano Okayama | 0.012 | 2 | 2026-12-06 |
| Oita Trinita | 0.001 | 0 | 2026-11-29 |
| Imabari | -0.004 | -1 | 2026-11-28 |
| Tokyo Verdy | -0.021 | -4 | 2026-12-05 |
| Montedio Yamagata | -0.041 | -7 | 2026-12-06 |
| Yokohama | -0.049 | -9 | 2026-12-05 |
| Tokushima Vortis | -0.058 | -10 | 2026-12-05 |
| Kyoto Sanga | -0.094 | -16 | 2026-12-05 |
| Kataller Toyama | -0.096 | -17 | 2026-12-06 |
| Cerezo Osaka | -0.104 | -18 | 2026-12-05 |
| Yokohama F. Marinos | -0.107 | -19 | 2026-12-06 |
| Shonan Bellmare | -0.148 | -26 | 2026-12-06 |
| Tochigi City | -0.177 | -31 | 2026-12-05 |
| Consadole Sapporo | -0.218 | -38 | 2026-12-05 |
| V-Varen Nagasaki | -0.237 | -41 | 2026-12-05 |
| Fujieda MYFC | -0.265 | -46 | 2026-12-05 |
| Blaublitz Akita | -0.308 | -54 | 2026-12-05 |
| Albirex Niigata | -0.363 | -63 | 2026-12-05 |
| Ventforet Kofu | -0.379 | -66 | 2026-12-05 |

## Largest price changes, unplayed fixtures

| competition | date | home | away | odds1_live | oddsX_live | odds2_live | odds1_shadow | oddsX_shadow | odds2_shadow | prob1_diff | state_home | state_away |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| j1 | 2027-04-24 | Tokyo | Yokohama F. Marinos | 2.05 | 3.6 | 3.25 | 1.6 | 4.0 | 5.25 | 0.14 | 0.709 | -0.107 |
| j1 | 2027-02-20 | Tokyo | V-Varen Nagasaki | 1.61 | 4.0 | 5.0 | 1.33 | 5.0 | 10.0 | 0.138 | 0.709 | -0.237 |
| j2 | 2027-02-20 | Sagan Tosu | Albirex Niigata | 2.45 | 3.25 | 2.75 | 1.85 | 3.45 | 4.15 | 0.1362 | 0.42 | -0.363 |
| j2 | 2027-05-03 | Sagan Tosu | Blaublitz Akita | 2.05 | 3.3 | 3.45 | 1.62 | 3.75 | 5.5 | 0.1345 | 0.42 | -0.308 |
| j1 | 2027-03-13 | Tokyo | Cerezo Osaka | 1.75 | 3.8 | 4.2 | 1.44 | 4.5 | 7.0 | 0.131 | 0.709 | -0.104 |
| j2 | 2027-05-03 | Vegalta Sendai | Albirex Niigata | 2.15 | 3.3 | 3.25 | 1.7 | 3.6 | 4.85 | 0.1216 | 0.292 | -0.363 |
| j2 | 2027-04-10 | Sagan Tosu | Consadole Sapporo | 2.2 | 3.25 | 3.2 | 1.75 | 3.5 | 4.6 | 0.1182 | 0.42 | -0.218 |
| j1 | 2027-04-10 | Tokyo | Fagiano Okayama | 1.75 | 3.75 | 4.15 | 1.47 | 4.3 | 6.5 | 0.1152 | 0.709 | 0.012 |
| j1 | 2027-05-09 | Tokyo | Tokyo Verdy | 1.62 | 4.0 | 5.0 | 1.38 | 4.75 | 8.0 | 0.113 | 0.709 | -0.021 |
| j1 | 2027-05-29 | Tokyo | Vissel Kobe | 2.15 | 3.6 | 3.0 | 1.75 | 3.8 | 4.25 | 0.1106 | 0.709 | 0.08 |
