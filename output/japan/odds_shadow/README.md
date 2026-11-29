# Odds shadow: live prices corrected by past closing odds

Run 2026-11-29 08:59 UTC. Live engine `hierarchical`; nothing here changes the published outputs one folder up.

States from 16784 league matches with closing odds (step k 0.3; a state unchanged for 365 days counts as 0). Tilts, fitted offline:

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
| all | 43 | 1.03908 | 1.03906 | -0.0 | 2.03 |  |
| j1 | 23 | 1.08748 | 1.09948 | 1.1 | 2.5 |  |
| j2 | 20 | 0.98343 | 0.96957 | -1.41 | 3.38 |  |
| with free closing odds | 15 | 1.1183 | 1.11966 |  |  | 1.13314 |

## Club states

Positive: the closing market has rated the club above the model in its recent matches (logit; `elo_points` is the same in Elo points). Clubs with a shadowed fixture to come.

| team | state | elo_points | last_odds |
|---|---|---|---|
| Tokyo | 0.717 | 125 | 2026-11-29 |
| Sagan Tosu | 0.472 | 82 | 2026-11-29 |
| Kashiwa Reysol | 0.461 | 80 | 2026-11-28 |
| Kawasaki Frontale | 0.387 | 67 | 2026-11-29 |
| Nagoya Grampus | 0.365 | 63 | 2026-11-29 |
| Sanfrecce Hiroshima | 0.309 | 54 | 2026-11-28 |
| Avispa Fukuoka | 0.301 | 52 | 2026-11-29 |
| Urawa Reds | 0.294 | 51 | 2026-11-28 |
| Gamba Osaka | 0.282 | 49 | 2026-11-29 |
| Vegalta Sendai | 0.281 | 49 | 2026-11-29 |
| Kashima Antlers | 0.251 | 44 | 2026-11-28 |
| JEF United | 0.248 | 43 | 2026-11-28 |
| Iwaki | 0.246 | 43 | 2026-11-29 |
| Jubilo Iwata | 0.191 | 33 | 2026-11-29 |
| Shimizu S-Pulse | 0.191 | 33 | 2026-11-28 |
| Omiya Ardija | 0.19 | 33 | 2026-11-28 |
| Vanraure Hachinohe | 0.148 | 26 | 2026-11-29 |
| Tegevajaro Miyazaki | 0.118 | 20 | 2026-11-29 |
| Vissel Kobe | 0.116 | 20 | 2026-11-28 |
| Fagiano Okayama | 0.102 | 18 | 2026-11-28 |
| Mito Hollyhock | 0.084 | 15 | 2026-11-29 |
| Tokyo Verdy | 0.03 | 5 | 2026-11-29 |
| Oita Trinita | 0.001 | 0 | 2026-11-29 |
| Imabari | -0.004 | -1 | 2026-11-28 |
| Yokohama | -0.008 | -1 | 2026-11-29 |
| Machida Zelvia | -0.017 | -3 | 2026-11-29 |
| Tokushima Vortis | -0.079 | -14 | 2026-11-29 |
| Yokohama F. Marinos | -0.109 | -19 | 2026-11-29 |
| Montedio Yamagata | -0.13 | -23 | 2026-11-29 |
| Shonan Bellmare | -0.136 | -24 | 2026-11-29 |
| Kyoto Sanga | -0.145 | -25 | 2026-11-28 |
| Consadole Sapporo | -0.15 | -26 | 2026-11-29 |
| Cerezo Osaka | -0.17 | -30 | 2026-11-28 |
| Tochigi City | -0.195 | -34 | 2026-11-29 |
| Blaublitz Akita | -0.224 | -39 | 2026-11-29 |
| Kataller Toyama | -0.249 | -43 | 2026-11-29 |
| V-Varen Nagasaki | -0.299 | -52 | 2026-11-29 |
| Fujieda MYFC | -0.349 | -61 | 2026-11-29 |
| Albirex Niigata | -0.431 | -75 | 2026-11-29 |
| Ventforet Kofu | -0.431 | -75 | 2026-11-29 |

## Largest price changes, unplayed fixtures

| competition | date | home | away | odds1_live | oddsX_live | odds2_live | odds1_shadow | oddsX_shadow | odds2_shadow | prob1_diff | state_home | state_away |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| j2 | 2027-02-20 | Sagan Tosu | Albirex Niigata | 2.45 | 3.25 | 2.75 | 1.75 | 3.5 | 4.5 | 0.1564 | 0.472 | -0.431 |
| j1 | 2027-02-20 | Tokyo | V-Varen Nagasaki | 1.6 | 4.0 | 5.25 | 1.3 | 5.25 | 11.0 | 0.1442 | 0.717 | -0.299 |
| j1 | 2027-03-13 | Tokyo | Cerezo Osaka | 1.75 | 3.8 | 4.15 | 1.42 | 4.5 | 7.5 | 0.1415 | 0.717 | -0.17 |
| j1 | 2027-04-24 | Tokyo | Yokohama F. Marinos | 1.95 | 3.6 | 3.5 | 1.53 | 4.15 | 5.75 | 0.1398 | 0.717 | -0.109 |
| j2 | 2027-05-03 | Vegalta Sendai | Albirex Niigata | 2.15 | 3.3 | 3.25 | 1.67 | 3.6 | 5.0 | 0.1307 | 0.281 | -0.431 |
| j2 | 2027-05-03 | Sagan Tosu | Blaublitz Akita | 2.1 | 3.3 | 3.3 | 1.67 | 3.6 | 5.0 | 0.1286 | 0.472 | -0.224 |
| j1 | 2027-05-15 | Machida Zelvia | Tokyo | 2.25 | 3.5 | 2.85 | 3.15 | 3.6 | 2.1 | -0.1207 | -0.017 | 0.717 |
| j2 | 2027-03-20 | Vegalta Sendai | Fujieda MYFC | 1.75 | 3.5 | 4.6 | 1.45 | 4.15 | 7.5 | 0.1201 | 0.281 | -0.349 |
| j2 | 2027-02-20 | Jubilo Iwata | Ventforet Kofu | 1.75 | 3.5 | 4.5 | 1.47 | 4.15 | 7.25 | 0.1193 | 0.191 | -0.431 |
| j1 | 2027-03-06 | Kyoto Sanga | Tokyo | 3.2 | 3.6 | 2.05 | 5.25 | 4.0 | 1.6 | -0.1177 | -0.145 | 0.717 |
