# Odds shadow: live prices corrected by past closing odds

Run 2026-12-13 10:03 UTC. Live engine `hierarchical`; nothing here changes the published outputs one folder up.

States from 16888 league matches with closing odds (step k 0.3; a state unchanged for 365 days counts as 0). Tilts, fitted offline:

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
| all | 89 | 1.05869 | 1.0486 | -0.95 | 1.22 |  |
| emperors_cup | 8 | 0.98954 | 0.98951 | -0.0 | 4.7 |  |
| j1 | 42 | 1.10797 | 1.09884 | -0.82 | 1.53 |  |
| j2 | 39 | 1.0198 | 1.00662 | -1.29 | 2.11 |  |
| with free closing odds | 32 | 1.14029 | 1.14624 |  |  | 1.1314 |

## Club states

Positive: the closing market has rated the club above the model in its recent matches (logit; `elo_points` is the same in Elo points). Clubs with a shadowed fixture to come.

| team | state | elo_points | last_odds |
|---|---|---|---|
| Sagan Tosu | 0.507 | 88 | 2026-12-12 |
| Sanfrecce Hiroshima | 0.444 | 77 | 2026-12-13 |
| Tokyo | 0.377 | 65 | 2026-12-13 |
| Nagoya Grampus | 0.348 | 60 | 2026-12-13 |
| Kashiwa Reysol | 0.32 | 56 | 2026-12-13 |
| JEF United | 0.31 | 54 | 2026-12-13 |
| Urawa Reds | 0.285 | 50 | 2026-12-13 |
| Jubilo Iwata | 0.274 | 48 | 2026-12-13 |
| Machida Zelvia | 0.269 | 47 | 2026-12-12 |
| Shimizu S-Pulse | 0.267 | 46 | 2026-12-12 |
| Gamba Osaka | 0.264 | 46 | 2026-12-12 |
| Kawasaki Frontale | 0.247 | 43 | 2026-12-13 |
| Cerezo Osaka | 0.196 | 34 | 2026-12-12 |
| Iwaki | 0.194 | 34 | 2026-12-12 |
| Vegalta Sendai | 0.189 | 33 | 2026-12-12 |
| Vanraure Hachinohe | 0.161 | 28 | 2026-12-13 |
| Tegevajaro Miyazaki | 0.132 | 23 | 2026-12-12 |
| Vissel Kobe | 0.084 | 15 | 2026-12-12 |
| Avispa Fukuoka | 0.078 | 14 | 2026-12-13 |
| Kashima Antlers | 0.027 | 5 | 2026-12-13 |
| Kyoto Sanga | 0.026 | 5 | 2026-12-13 |
| Tokyo Verdy | 0.026 | 5 | 2026-12-12 |
| Yokohama F. Marinos | 0.017 | 3 | 2026-12-13 |
| Montedio Yamagata | -0.013 | -2 | 2026-12-13 |
| Consadole Sapporo | -0.017 | -3 | 2026-12-12 |
| Oita Trinita | -0.032 | -6 | 2026-12-12 |
| Shonan Bellmare | -0.038 | -7 | 2026-12-13 |
| Omiya Ardija | -0.057 | -10 | 2026-12-12 |
| Mito Hollyhock | -0.06 | -10 | 2026-12-13 |
| Imabari | -0.066 | -11 | 2026-12-13 |
| Yokohama | -0.083 | -14 | 2026-12-12 |
| Tokushima Vortis | -0.095 | -17 | 2026-12-12 |
| Kataller Toyama | -0.116 | -20 | 2026-12-12 |
| V-Varen Nagasaki | -0.179 | -31 | 2026-12-13 |
| Tochigi City | -0.193 | -34 | 2026-12-12 |
| Albirex Niigata | -0.203 | -35 | 2026-12-13 |
| Fagiano Okayama | -0.228 | -40 | 2026-12-13 |
| Fujieda MYFC | -0.248 | -43 | 2026-12-12 |
| Ventforet Kofu | -0.369 | -64 | 2026-12-12 |
| Blaublitz Akita | -0.388 | -67 | 2026-12-12 |

## Largest price changes, unplayed fixtures

| competition | date | home | away | odds1_live | oddsX_live | odds2_live | odds1_shadow | oddsX_shadow | odds2_shadow | prob1_diff | state_home | state_away |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| j2 | 2027-05-03 | Sagan Tosu | Blaublitz Akita | 2.0 | 3.35 | 3.6 | 1.53 | 3.85 | 6.5 | 0.1598 | 0.507 | -0.388 |
| j2 | 2027-02-20 | Jubilo Iwata | Ventforet Kofu | 1.8 | 3.45 | 4.25 | 1.5 | 4.0 | 7.0 | 0.1226 | 0.274 | -0.369 |
| j2 | 2027-02-20 | Sagan Tosu | Albirex Niigata | 2.5 | 3.25 | 2.75 | 1.9 | 3.4 | 3.85 | 0.1226 | 0.507 | -0.203 |
| j2 | 2027-04-24 | Sagan Tosu | Tokushima Vortis | 2.05 | 3.3 | 3.45 | 1.67 | 3.6 | 5.0 | 0.1146 | 0.507 | -0.095 |
| j2 | 2027-03-13 | Sagan Tosu | Imabari | 1.72 | 3.6 | 4.75 | 1.45 | 4.15 | 7.5 | 0.1122 | 0.507 | -0.066 |
| j1 | 2027-02-13 | Sanfrecce Hiroshima | Fagiano Okayama | 1.75 | 3.75 | 4.15 | 1.5 | 4.25 | 6.25 | 0.1119 | 0.444 | -0.228 |
| j2 | 2027-03-17 | Fujieda MYFC | Sagan Tosu | 3.45 | 3.3 | 2.05 | 5.5 | 3.75 | 1.61 | -0.1059 | -0.248 | 0.507 |
| j2 | 2027-03-06 | Sagan Tosu | Montedio Yamagata | 1.83 | 3.45 | 4.25 | 1.53 | 3.85 | 6.5 | 0.1048 | 0.507 | -0.013 |
| j2 | 2027-03-17 | Blaublitz Akita | Jubilo Iwata | 2.62 | 3.25 | 2.6 | 3.6 | 3.35 | 2.0 | -0.1026 | -0.388 | 0.274 |
| j1 | 2027-04-10 | Tokyo | Fagiano Okayama | 1.75 | 3.75 | 4.15 | 1.5 | 4.25 | 6.25 | 0.1017 | 0.377 | -0.228 |
