"""
Write the public accuracy page, docs/ACCURACY.md.

    python tools/accuracy.py japan
    python tools/accuracy.py japan --odds matched.csv    # adds Bet365 for J2, J3, JFL and the cups

Uses the live engine and settings, walking forward as tools/backtest.py does. J1 is compared with the average closing odds of
football-data.co.uk, which are in this repository. --odds: a private CSV (not in the repository) with tournament, date, home,
away, b365_close_1, b365_close_x, b365_close_2; only averages are published. Rerun after a model change and a few times a season.
"""

import argparse
import sys
from pathlib import Path

import numpy as np
import pandas as pd
from scipy.optimize import brentq

sys.path.insert(0, str(Path(__file__).resolve().parent))
import backtest as bt  # noqa: E402
from soccermodel.odds_shadow import attach_odds  # noqa: E402
from soccermodel.report import _md  # noqa: E402

BANDS = [0, .1, .2, .3, .4, .5, .6, .7, .8, .9, 1]
P = ['p1', 'px', 'p2']


def gain(loss, base) -> str:
    d = np.asarray(loss) - np.asarray(base)
    return f"{100 * d.mean() / np.mean(base):+.1f}% ± {100 * d.std(ddof=1) / np.sqrt(len(d)) / np.mean(base):.1f}"


def score_table(d, names, loss, base, label, reference, season) -> pd.DataFrame:
    rows = []
    for t, name in names.items():
        g = d[d['tournament'] == t]
        for when, m in ((f'{bt.FROM_SEASON} on', g), (f'{season} only', g[g['season'] == season])):
            if len(m) > 1:
                rows.append({'Competition': name, 'Seasons': when, 'Matches': f'{len(m):,}', label: f'{m[loss].mean():.3f}',
                             reference: f'{m[base].mean():.3f}', 'Difference': gain(m[loss], m[base])})
    return pd.DataFrame(rows)


def calibration(prob, hit) -> pd.DataFrame:
    """Forecast v observed frequency by probability band, bands with fewer than 50 forecasts left out."""
    c = pd.DataFrame({'p': np.asarray(prob, dtype=float), 'hit': np.asarray(hit, dtype=float)})
    g = c.groupby(pd.cut(c['p'], BANDS), observed=True).agg(n=('p', 'size'), p=('p', 'mean'), hit=('hit', 'mean'))
    g = g[g['n'] >= 50]
    return pd.DataFrame({'Forecast': [f'{100 * i.left:.0f}–{100 * i.right:.0f}%' for i in g.index],
                         'Forecasts': [f'{n:,}' for n in g['n']], 'Average forecast': [f'{100 * v:.1f}%' for v in g['p']],
                         'Happened': [f'{100 * v:.1f}%' for v in g['hit']]})


def fair(odds: np.ndarray) -> np.ndarray:
    """Probabilities without the margin (power method); NaN where the odds are missing or odd."""
    q = 1 / odds
    out = np.full(q.shape, np.nan)
    for i, r in enumerate(q):
        if np.isfinite(r).all() and 1 < r.sum() < 1.25:
            out[i] = r ** brentq(lambda k: (r ** k).sum() - 1, 0.5, 4)
    return out


def bookmaker(data, d: pd.DataFrame, names: dict, private: str = None) -> list:
    fd = data.cfg['odds_shadow']['football_data']
    free = pd.read_csv(data.cfg['dir'] / fd['file'], encoding='utf-8-sig')
    free = pd.DataFrame({'date': pd.to_datetime(free['Date'], dayfirst=True), 'home': free['Home'].str.strip().replace(fd['names']),
                         'away': free['Away'].str.strip().replace(fd['names']), **{o: free[c] for o, c in zip('123', fd['columns'])}})
    sources = [('J1 League', 'average of bookmakers', free)]
    if private:
        o = pd.read_csv(private, low_memory=False, parse_dates=['date'])
        o = o.rename(columns={'b365_close_1': '1', 'b365_close_x': '2', 'b365_close_2': '3'})
        sources += [(t, 'Bet365', o[o['tournament'].str.startswith(t)][['date', 'home', 'away', '1', '2', '3']])
                    for t in names if t != 'J1 League']
    rows = []
    for t, source, odds in sources:
        g = d[d['tournament'] == t]
        m = attach_odds(g, odds.dropna().drop_duplicates(['date', 'home', 'away']))
        q = fair(m[['1', '2', '3']].to_numpy(float))
        ok = ~np.isnan(q[:, 0])
        m, q = m[ok], q[ok]
        home = q[:, 0] >= q[:, 2]
        rows.append({'Competition': names[t], 'Closing odds': source, 'Matches with odds': f'{len(m):,} of {len(g):,}',
                     'Model behind by': gain(m['loss'], bt.losses(q, m['outcome'])).lstrip('+'),
                     'Favourite: model': f"{100 * np.where(home, m['p1'], m['p2']).mean():.1f}%",
                     'bookmaker': f'{100 * np.where(home, q[:, 0], q[:, 2]).mean():.1f}%',
                     'won': f"{100 * np.where(home, m['outcome'] == 0, m['outcome'] == 2).mean():.1f}%"})
    lines = ['## Against bookmakers', '',
             "The last odds before kick-off, with the margin taken out. They also know line-ups, injuries and transfers, which this "
             "model doesn't. The last three columns are the average chance the model and the bookmaker gave the bookmaker's "
             "favourite, and how often it won.", '', _md(pd.DataFrame(rows)), '',
             "**Don't read a difference between these prices and the market as value.** "
             "The J1 odds come from [football-data.co.uk](https://www.football-data.co.uk/)."]
    return lines + ([lines.pop() + " The Bet365 odds aren't in this repository."] if private else []) + ['']


def coverage(data) -> pd.DataFrame:
    sds = (data.cfg.get('simulation') or {}).get('rating_error') or {}
    rows = []
    for t, name in data.names.items():
        o = bt.simulated_points(bt.finished(data, t, bt.FROM_SEASON), (float(sds.get(t, 0)),), n_sims=1000)
        rows.append({'League': name, **{f'{100 * s:.0f}% played': f'{100 * v:.0f}%' for s, v in o.groupby('stage')['in80'].mean().items()}})
    return pd.DataFrame(rows)


def page(country: str, odds: str = None) -> str:
    data = bt.Data(country)
    cups = {c['results_prefix']: c for c in data.cfg['cups'].values()}
    names = {**data.names, **{k: c['name'] for k, c in cups.items()}}
    d = pd.concat([*(bt.league_prices(data, t, first=bt.FROM_SEASON) for t in data.names),
                   *(bt.cup_prices(data, c) for c in cups.values())], ignore_index=True)
    tot, season = bt.totals(data), data.cfg['season']
    hit = np.concatenate([d['outcome'] == i for i in range(3)])
    return '\n'.join([
        f"# How accurate is it? ({data.cfg['name']})", '',
        f"Matches from {bt.FROM_SEASON} to {data.results['date'].max():%d %B %Y}. Written by `tools/accuracy.py`.", '',
        "Every match is priced only with results from before it. **The settings are another matter:** the rating settings were "
        f"fitted on the seasons before {season}, and others (rating error, method for total goals) were tested on these same matches. So "
        f"the long-run figures flatter the model somewhat; the {season} rows are the fairer test, on fewer matches. Prices published "
        "before kick-off are logged and scored in the [comparison run](../output/japan/odds_shadow/README.md).", '',
        "The spring 2026 special season (100 Year Vision League) counts in the ratings but isn't scored here.", '',
        '## Match odds (1X2, 90 minutes)', '',
        "Log loss measures forecast error: a match costs −ln(the chance given to what happened), so 50% costs 0.69 and 25% costs 1.39. "
        "Lower is better. ± is the standard error: a difference smaller than twice its ± could be luck. The reference gives every match "
        "the competition's average home, draw and away shares.", '',
        _md(score_table(d, names, 'loss', 'naive', 'Model', 'Averages', season)), '',
        "Clubs within a Japanese league are close in strength, so the averages are hard to beat by much. The cups often pair strong and "
        "weak clubs, which makes them easier to forecast.", '',
        'When the model says 60%, does it happen 60% of the time? Home, draw and away together, all competitions:', '',
        _md(calibration(np.concatenate([d[c] for c in P]), hit)), '',
        '## Over/under 2.5 goals', '',
        "Log loss against giving every match the league's average goals. **The edge is small:** goals are hard to predict.", '',
        _md(score_table(tot, data.names, 'fitted', 'average', 'Model', 'League average', season)), '',
        'Chance of over 2.5, all leagues:', '', _md(calibration(tot['p_over'], tot['over'])), '',
        '## Season simulations', '',
        "How often a club's points over the rest of the season fell inside the 80% range simulated at each stage (finished seasons). Lower "
        'than 80% means too confident. Points are whole numbers, so even perfect forecasts would score a little above 80%.', '',
        _md(coverage(data)), '',
        'The cups have too few ties a season to check their outrights this way.', '',
        *bookmaker(data, d, names, odds)])


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description='Write docs/ACCURACY.md')
    parser.add_argument('country')
    parser.add_argument('--odds')
    args = parser.parse_args()
    out = bt.ROOT / 'docs' / 'ACCURACY.md'
    out.write_text(page(args.country, args.odds), encoding='utf-8', newline='\n')
    print(f'written: {out}')
