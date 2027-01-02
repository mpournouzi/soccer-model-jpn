# Odds shadow: live prices corrected by past closing odds

Run 2027-01-02 09:45 UTC. Live engine `hierarchical`; nothing here changes the published outputs one folder up.

States from 16909 league matches with closing odds (step k 0.3; a state unchanged for 365 days counts as 0). Tilts, fitted offline:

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
| all | 108 | 1.06557 | 1.06036 | -0.49 | 1.03 |  |
| emperors_cup | 15 | 1.05479 | 1.06582 | 1.05 | 2.49 |  |
| j1 | 54 | 1.10162 | 1.09766 | -0.36 | 1.26 |  |
| j2 | 39 | 1.0198 | 1.00662 | -1.29 | 2.11 |  |
| with free closing odds | 54 | 1.10162 | 1.09766 |  |  | 1.08846 |

## Club states

Positive: the closing market has rated the club above the model in its recent matches (logit; `elo_points` is the same in Elo points). Clubs with a shadowed fixture to come.

| team | state | elo_points | last_odds |
|---|---|---|---|
| Sagan Tosu | 0.507 | 88 | 2026-12-12 |
| Sanfrecce Hiroshima | 0.497 | 86 | 2026-12-19 |
| JEF United | 0.419 | 73 | 2026-12-19 |
| Tokyo | 0.325 | 56 | 2026-12-19 |
| Urawa Reds | 0.32 | 56 | 2026-12-19 |
| Kashiwa Reysol | 0.307 | 53 | 2026-12-19 |
| Kawasaki Frontale | 0.298 | 52 | 2026-12-19 |
| Nagoya Grampus | 0.295 | 51 | 2026-12-19 |
| Jubilo Iwata | 0.274 | 48 | 2026-12-13 |
| Gamba Osaka | 0.27 | 47 | 2026-12-19 |
| Machida Zelvia | 0.245 | 43 | 2026-12-19 |
| Avispa Fukuoka | 0.23 | 40 | 2026-12-19 |
| Iwaki | 0.194 | 34 | 2026-12-12 |
| Vegalta Sendai | 0.189 | 33 | 2026-12-12 |
| Vanraure Hachinohe | 0.161 | 28 | 2026-12-13 |
| Tegevajaro Miyazaki | 0.132 | 23 | 2026-12-12 |
| Shimizu S-Pulse | 0.115 | 20 | 2026-12-19 |
| Vissel Kobe | 0.104 | 18 | 2026-12-19 |
| Cerezo Osaka | 0.087 | 15 | 2026-12-19 |
| Kashima Antlers | 0.043 | 7 | 2026-12-19 |
| Yokohama F. Marinos | -0.002 | 0 | 2026-12-19 |
| Mito Hollyhock | -0.008 | -1 | 2026-12-19 |
| Tokyo Verdy | -0.01 | -2 | 2026-12-19 |
| Montedio Yamagata | -0.013 | -2 | 2026-12-13 |
| Consadole Sapporo | -0.017 | -3 | 2026-12-12 |
| Oita Trinita | -0.032 | -6 | 2026-12-12 |
| Shonan Bellmare | -0.038 | -7 | 2026-12-13 |
| Omiya Ardija | -0.057 | -10 | 2026-12-12 |
| Imabari | -0.066 | -11 | 2026-12-13 |
| Kyoto Sanga | -0.078 | -14 | 2026-12-19 |
| Yokohama | -0.083 | -14 | 2026-12-12 |
| Tokushima Vortis | -0.095 | -17 | 2026-12-12 |
| Kataller Toyama | -0.116 | -20 | 2026-12-12 |
| Fagiano Okayama | -0.124 | -22 | 2026-12-19 |
| Tochigi City | -0.193 | -34 | 2026-12-12 |
| Albirex Niigata | -0.203 | -35 | 2026-12-13 |
| V-Varen Nagasaki | -0.213 | -37 | 2026-12-19 |
| Fujieda MYFC | -0.248 | -43 | 2026-12-12 |
| Ventforet Kofu | -0.369 | -64 | 2026-12-12 |
| Blaublitz Akita | -0.388 | -67 | 2026-12-12 |

## Largest price changes, unplayed fixtures

| competition | date | home | away | odds1_live | oddsX_live | odds2_live | odds1_shadow | oddsX_shadow | odds2_shadow | prob1_diff | state_home | state_away |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| j2 | 2027-05-03 | Sagan Tosu | Blaublitz Akita | 2.0 | 3.35 | 3.6 | 1.53 | 3.85 | 6.5 | 0.1598 | 0.507 | -0.388 |
| j2 | 2027-02-20 | Sagan Tosu | Albirex Niigata | 2.5 | 3.25 | 2.75 | 1.9 | 3.4 | 3.85 | 0.1226 | 0.507 | -0.203 |
| j2 | 2027-02-20 | Jubilo Iwata | Ventforet Kofu | 1.8 | 3.45 | 4.25 | 1.5 | 4.0 | 7.0 | 0.1226 | 0.274 | -0.369 |
| j2 | 2027-04-24 | Sagan Tosu | Tokushima Vortis | 2.05 | 3.3 | 3.45 | 1.67 | 3.6 | 5.0 | 0.1146 | 0.507 | -0.095 |
| j2 | 2027-03-13 | Sagan Tosu | Imabari | 1.72 | 3.6 | 4.75 | 1.45 | 4.15 | 7.5 | 0.1122 | 0.507 | -0.066 |
| j1 | 2027-05-09 | Sanfrecce Hiroshima | V-Varen Nagasaki | 1.6 | 4.0 | 5.25 | 1.36 | 4.75 | 8.5 | 0.108 | 0.497 | -0.213 |
| j2 | 2027-03-17 | Fujieda MYFC | Sagan Tosu | 3.45 | 3.3 | 2.05 | 5.5 | 3.75 | 1.61 | -0.1059 | -0.248 | 0.507 |
| j2 | 2027-03-06 | Sagan Tosu | Montedio Yamagata | 1.83 | 3.45 | 4.25 | 1.53 | 3.85 | 6.5 | 0.1048 | 0.507 | -0.013 |
| j1 | 2027-04-24 | V-Varen Nagasaki | JEF United | 2.4 | 3.5 | 2.65 | 3.2 | 3.6 | 2.05 | -0.103 | -0.213 | 0.419 |
| j1 | 2027-02-13 | Sanfrecce Hiroshima | Fagiano Okayama | 1.72 | 3.8 | 4.3 | 1.47 | 4.3 | 6.5 | 0.1029 | 0.497 | -0.124 |
