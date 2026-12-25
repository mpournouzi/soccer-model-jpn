"""
Walk-forward backtests: every match is priced with what was known before it (90-minute results).

    python tools/backtest.py japan scale        # how much a rating gap counts (Davidson scale) in each league
    python tools/backtest.py japan totals       # over/under 2.5: fitted totals v goals per game x tilts
    python tools/backtest.py japan simulation   # rating error in the season simulations

Ratings are pre-match. Home advantage and draw rates come from earlier matches of the competition; the draw calibration,
the total goals and the cup values are refitted at each season start on earlier seasons. The settings in the config, and
the home advantage used while updating the ratings, come from the whole history, so old matches are priced with a little
knowledge of later ones. docs/TESTS.md has the results.
"""

import argparse
import sys
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from soccermodel.cup import cup_rounds  # noqa: E402
from soccermodel.data import load_config, load_initial_elo, load_results  # noqa: E402
from soccermodel.goals import TILT_UPDATE, compute_tilts, fit_totals  # noqa: E402
from soccermodel.params import cup_phase_params  # noqa: E402
from soccermodel.pipeline import rate  # noqa: E402
from soccermodel.poisson import calibrate_draw_rate, davidson, nu_from_draw_rate, over_prob  # noqa: E402

FROM_SEASON = '2021'
MIN_PAST = 200                     # matches a league needs before its first scored season
STAGES = (0.05, 0.25, 0.5, 0.75)   # share of the season played when the simulations start


class Data:
    def __init__(self, country: str):
        self.cfg = load_config(ROOT / 'data' / country)
        self.results = load_results(self.cfg)
        _, self.params, _, hist, _, _ = rate(self.cfg, self.results, load_initial_elo(self.cfg))
        self.hist = hist.reset_index(drop=True)
        self.hist['outcome'] = np.where(hist['hg_90'] > hist['ag_90'], 0, np.where(hist['hg_90'] < hist['ag_90'], 2, 1))
        self.hist['goals'] = self.hist['hg_90'] + self.hist['ag_90']
        self.names = {lg['tournament']: lg['name'] for lg in self.cfg['leagues'].values()}


def losses(p: np.ndarray, outcome) -> np.ndarray:
    return -np.log(np.clip(p[np.arange(len(p)), np.asarray(outcome)], 1e-12, None))


def binary_loss(p, hit) -> np.ndarray:
    p = np.clip(np.asarray(p, dtype=float), 1e-6, 1 - 1e-6)
    return -np.where(hit, np.log(p), np.log(1 - p))


def change(loss, base) -> str:
    """Relative change in log loss with its standard error; negative = better."""
    d = np.asarray(loss) - np.asarray(base)
    return f"{100 * d.mean() / np.mean(base):+.2f}% ±{100 * d.std(ddof=1) / np.sqrt(len(d)) / np.mean(base):.2f}"


def league_prices(data: Data, tournament: str, scale: float = None, first: str = '') -> pd.DataFrame:
    """One league's matches from season `first` on with p1, px, p2, their loss, and the loss of the league's earlier averages."""
    g = data.hist[data.hist['tournament'] == tournament].reset_index(drop=True)
    spread = 400 / (scale or data.params.scale.get(tournament, 400))
    share = np.stack([(g['outcome'] == o).cumsum().shift(fill_value=0) for o in range(3)], axis=1) / \
        np.maximum(np.arange(len(g)), 1)[:, None]                                   # earlier matches only
    out = []
    for season, idx in g.groupby('season').groups.items():
        i0 = idx.min()
        if i0 < MIN_PAST or season < first:
            continue
        past, m, sh = g.iloc[:i0], g.loc[idx].copy(), share[idx]
        hfa0, draws = 400 * np.log10(share[i0][0] / share[i0][2]), share[i0][1]
        bump = calibrate_draw_rate((past['home_elo'] - past['away_elo']) * spread + hfa0, draws) - draws
        m['hfa'] = 400 * np.log10(sh[:, 0] / sh[:, 2])
        m['nu'] = nu_from_draw_rate(sh[:, 1] + bump)
        m['diff'] = (m['home_elo'] - m['away_elo']) * spread + m['hfa']
        p = np.stack(davidson(m['diff'].to_numpy(), m['nu'].to_numpy()), axis=1)
        m[['p1', 'px', 'p2']] = p
        m['loss'] = losses(p, m['outcome'])
        m['naive'] = losses(np.tile(share[i0], (len(m), 1)), m['outcome'])
        out.append(m)
    return pd.concat(out, ignore_index=True)


def cup_prices(data: Data, cup: dict, first: str = FROM_SEASON) -> pd.DataFrame:
    """One cup's matches, priced as the live run prices them (early/late values); finals are neutral."""
    neutral = {t for t, v in data.cfg['tournaments'].items() if str(v.get('hfa')) == '0' and t.endswith('Final')}
    neutral |= {r['tournament'] for r in cup_rounds(cup) if r.get('neutral')}
    g = data.hist[data.hist['tournament'].str.startswith(cup['results_prefix'])]
    out = []
    for season, m in g[g['season'] >= first].groupby('season'):
        before = data.hist[data.hist['season'] < season]
        values, _ = cup_phase_params(before, data.cfg, cup)
        past = g[g['season'] < season]
        early = m['tournament'].isin(cup['early'])
        v = {k: np.where(early, values['early'][k], values['late'][k]) for k in ('hfa', 'draw_rate')}
        diff = m['home_elo'] - m['away_elo'] + np.where(m['tournament'].isin(neutral), 0.0, v['hfa'])
        p = np.stack(davidson(diff.to_numpy(), nu_from_draw_rate(v['draw_rate'])), axis=1)
        avg = np.bincount(past['outcome'], minlength=3) / len(past)
        out.append(m.assign(tournament=cup['results_prefix'], p1=p[:, 0], px=p[:, 1], p2=p[:, 2], loss=losses(p, m['outcome']),
                            naive=losses(np.tile(avg, (len(m), 1)), m['outcome'])))
    return pd.concat(out, ignore_index=True)


def totals(data: Data) -> pd.DataFrame:
    """Over 2.5 per league match: loss of the league average, of goals x tilts and of the fitted totals."""
    hist = data.hist
    n = hist.groupby('tournament').cumcount()
    hist['average'] = ((hist.groupby('tournament')['goals'].cumsum() - hist['goals']) / n.where(n >= 30)).fillna(2.5)
    update = float((data.cfg.get('total_goals') or {}).get('tilt_update', TILT_UPDATE))
    hist['tilt_old'] = compute_tilts(data.results, data.params, history=True)[1]
    hist['tilt_new'] = compute_tilts(data.results, data.params, update, history=True)[1]
    out = []
    for t in data.names:
        g = league_prices(data, t)
        for season in sorted(g['season'].unique()):
            past, m = g[g['season'] < season], g[g['season'] == season]
            if season < FROM_SEASON or len(past) < MIN_PAST:
                continue
            f = fit_totals(past['diff'], past['tilt_new'], past['average'], past['goals'])
            total = m['average'] * np.exp(f['level'] + f['gap'] * m['diff'].abs() / 100) * m['tilt_new'] ** f['tilt']
            hit = (m['goals'] > 2.5).to_numpy()
            p = {k: [over_prob(x) for x in v] for k, v in
                 (('average', m['average']), ('tilts', m['average'] * m['tilt_old']), ('fitted', total))}
            out.append(pd.DataFrame({k: binary_loss(v, hit) for k, v in p.items()}).assign(
                tournament=t, season=season, p_over=p['fitted'], over=hit, gap=f['gap'], tilt=f['tilt']))
    return pd.concat(out, ignore_index=True)


def simulated_points(prices: pd.DataFrame, sds, stages=STAGES, n_sims: int = 300) -> pd.DataFrame:
    """
    Points over the rest of the season, simulated from the ratings at each stage of every season in `prices` (one league):
    per season, club, stage and rating error (sd), the CRPS and whether the actual points fall in the 80% range.
    """
    out, win, lose = [], np.array([3, 1, 0]), np.array([0, 1, 3])
    for season, g in prices.groupby('season'):
        seen, count = {}, pd.concat([g['home'], g['away']]).value_counts()
        prog = []
        for h, a in zip(g['home'], g['away']):                                             # mean share of the season the two sides have played
            prog.append((seen.get(h, 0) + 0.5) / count[h] / 2 + (seen.get(a, 0) + 0.5) / count[a] / 2)
            seen[h], seen[a] = seen.get(h, 0) + 1, seen.get(a, 0) + 1
        prog = np.array(prog)
        for stage in stages:
            rest, now = g[prog >= stage], {}
            for r in rest.itertuples():
                now.setdefault(r.home, r.home_elo)
                now.setdefault(r.away, r.away_elo)
            col = {team: i for i, team in enumerate(now)}
            h, a = rest['home'].map(col).to_numpy(), rest['away'].map(col).to_numpy()
            home, away = np.eye(len(col))[h], np.eye(len(col))[a]
            y = rest['outcome'].to_numpy()
            actual = win[y] @ home + lose[y] @ away
            rng = np.random.default_rng(1)
            z, u = rng.normal(size=(n_sims, len(col))), rng.random((n_sims, len(rest)))
            for sd in sds:
                r = np.array(list(now.values())) + z * sd * np.sqrt(1 - stage)
                p1, px, _ = davidson(r[:, h] - r[:, a] + rest['hfa'].to_numpy(), rest['nu'].to_numpy())
                o = np.where(u < p1, 0, np.where(u < p1 + px, 1, 2))
                pts = win[o] @ home + lose[o] @ away
                x, w = np.sort(pts, axis=0), 2 * np.arange(1, n_sims + 1) - n_sims - 1
                crps = np.abs(pts - actual).mean(axis=0) - (x * w[:, None]).sum(axis=0) / n_sims ** 2
                lo, hi = np.quantile(pts, [0.1, 0.9], axis=0)
                out.append(pd.DataFrame({'season': season, 'stage': stage, 'sd': sd, 'crps': crps,
                                         'in80': (actual >= lo) & (actual <= hi)}))
    return pd.concat(out, ignore_index=True)


def finished(data: Data, tournament: str, first: str) -> pd.DataFrame:
    """A league's prices for finished seasons, without the play-offs that carry its label."""
    g = league_prices(data, tournament, first=first)
    return g[g['season'] != data.cfg['season']].pipe(lambda x: x[~x.duplicated(['season', 'home', 'away'])]).reset_index(drop=True)


def scale_section(data: Data):
    print(f"1X2 log loss against scale 400, seasons {FROM_SEASON} on")
    for t in data.names:
        base = league_prices(data, t, 400, FROM_SEASON)['loss']
        print(f"   {t:10s} n={len(base):5d}  " + '  '.join(
            f"{s}: {change(league_prices(data, t, s, FROM_SEASON)['loss'], base)}" for s in (300, 350, 450)))


def totals_section(data: Data):
    d = totals(data)
    print(f"Over/under 2.5 log loss, seasons {FROM_SEASON} on")
    for t in [*data.names, 'all']:
        r = d if t == 'all' else d[d['tournament'] == t]
        print(f"   {t:10s} n={len(r):5d}  fitted v tilts {change(r['fitted'], r['tilts'])} | v league average: tilts "
              f"{change(r['tilts'], r['average'])}, fitted {change(r['fitted'], r['average'])} | latest fit: gap "
              f"{r['gap'].iloc[-1]:+.3f} per 100 Elo, tilt {r['tilt'].iloc[-1]:.2f}")


def simulation_section(data: Data, sds=(0, 40, 60, 80, 100, 120)):
    print("Points error (CRPS) against no rating error, 2016 to 2020 and 2021 on; then the share of clubs in the 80% range "
          f"at {' / '.join(f'{100 * s:.0f}%' for s in STAGES)} of the season")
    for t in data.names:
        o = simulated_points(finished(data, t, '2016'), sds)
        mean = o.groupby(['season', 'stage', 'sd'])['crps'].mean().unstack('sd')
        rel = 100 * (mean.div(mean[0], axis=0) - 1).groupby('season').mean()
        late = rel.index >= '2021'
        for sd in sds:
            c = o[(o['sd'] == sd) & (o['season'] >= '2021')].groupby('stage')['in80'].mean()
            print(f"   {t if sd == sds[0] else '':10s} sd {sd:3d}  {rel.loc[~late, sd].mean():+5.1f}%  {rel.loc[late, sd].mean():+5.1f}%   "
                  + ' / '.join(f'{100 * v:.0f}%' for v in c))


if __name__ == '__main__':
    sections = {'scale': scale_section, 'totals': totals_section, 'simulation': simulation_section}
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument('country')
    parser.add_argument('section', choices=sections)
    args = parser.parse_args()
    sections[args.section](Data(args.country))
