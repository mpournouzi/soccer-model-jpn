"""
Expected goals from Elo difference (Davidson model with team tilts) - port of jpn.py / gr.py.

The lambda lookup stores home_ratio = expg1 / total for each Elo difference (incl. HFA),
solved so that the Poisson home-win probability matches the Davidson home-win probability.
"""

import pickle
from pathlib import Path

import numpy as np
import pandas as pd
from scipy.optimize import minimize

from .poisson import davidson, nu_from_draw_rate, pmf, solve_lambdas

TILT_UPDATE = 0.02
LOOKUP_RANGE = 800


class LambdaLookup:
    def __init__(self, draw_rate: float, ref_total: float, step: int = 5, cache_dir: Path = None):
        self.draw_rate = round(draw_rate, 3)
        self.nu = nu_from_draw_rate(self.draw_rate)
        self.ref_total = round(ref_total, 2)
        self.step = step
        cache = None
        if cache_dir:
            cache = Path(cache_dir) / f'lambda_dr{self.draw_rate:.3f}_tg{self.ref_total:.2f}_s{step}.pkl'
        if cache and cache.exists():
            with open(cache, 'rb') as f:
                self.keys, self.ratios = pickle.load(f)
            return
        self.keys = np.arange(-LOOKUP_RANGE, LOOKUP_RANGE + 1, step)
        ratios = []
        for d in self.keys:
            target, _, _ = davidson(d, self.nu)
            lh, la = solve_lambdas(d, float(target), self.ref_total)
            ratios.append(lh / (lh + la))
        self.ratios = np.array(ratios)
        if cache:
            cache.parent.mkdir(parents=True, exist_ok=True)
            with open(cache, 'wb') as f:
                pickle.dump((self.keys, self.ratios), f)

    def expg(self, elo_diff_adj, total_goals):
        """(expg1, expg2) - linear interpolation between lookup points; works on arrays."""
        ratio = np.interp(elo_diff_adj, self.keys, self.ratios)
        return total_goals * ratio, total_goals * (1 - ratio)

    def table(self) -> pd.DataFrame:
        return pd.DataFrame({'elo_diff_adj': self.keys, 'home_ratio': self.ratios.round(6),
                             'away_ratio': (1 - self.ratios).round(6)})


class GoalSplit:
    """
    Home share of a match's expected goals: the share at which the Poisson P(home win) - P(away win) equals
    the priced one at that match's own expected total. Interpolated from a table over totals and shares.
    """
    TOTALS = np.arange(0.5, 8.01, 0.25)
    SHARES = np.linspace(0.02, 0.98, 97)

    def __init__(self):
        self.edge = np.empty((len(self.TOTALS), len(self.SHARES)))
        for i, total in enumerate(self.TOTALS):
            for j, share in enumerate(self.SHARES):
                home, away = np.cumsum(pmf(total * share)), np.cumsum(pmf(total * (1 - share)))
                p_home = np.diff(home) @ away[:-1]              # sum over h of P(home = h) P(away < h)
                p_away = np.diff(away) @ home[:-1]
                self.edge[i, j] = p_home - p_away

    def share(self, edge: float, total: float) -> float:
        x = float(np.clip((total - self.TOTALS[0]) / 0.25, 0, len(self.TOTALS) - 1.001))
        i = int(x)
        lo, hi = (np.interp(edge, self.edge[k], self.SHARES) for k in (i, i + 1))
        return float(lo + (hi - lo) * (x - i))


def fit_totals(elo_diff_adj, tilt_product, league_goals, goals) -> dict:
    """
    Expected total goals = league goals x exp(level + gap x |elo_diff_adj| / 100) x (home tilt x away tilt) ** tilt.
    Poisson maximum likelihood on past matches: one-sided matches have more goals than even ones, and
    only part of a tilt carries over to the next match.
    """
    x = np.column_stack([np.ones(len(goals)), np.abs(elo_diff_adj) / 100, np.log(tilt_product)])
    offset, y = np.log(np.broadcast_to(league_goals, len(x)).astype(float)), np.asarray(goals, dtype=float)
    ridge = np.array([0.0, 1.0, 1.0])

    def nll(b):
        eta = offset + x @ b
        lam = np.exp(eta)
        return (lam - y * eta).sum() + 0.5 * (ridge * b * b).sum(), x.T @ (lam - y) + ridge * b

    b = minimize(nll, [0.0, 0.0, 0.5], jac=True, method='L-BFGS-B').x
    return {'level': float(b[0]), 'gap': float(b[1]), 'tilt': float(b[2])}


def compute_tilts(results: pd.DataFrame, params, update: float = TILT_UPDATE, history: bool = False):
    """
    Team tilt = tendency for a team's matches to have more (>1) or fewer (<1) goals.
    Each tournament is measured against its own average total goals. update: weight of the latest match.
    history: also return home tilt x away tilt before every match.
    """
    tilts, before = {}, []
    base_by_t = {t: params.avg_goals(t) for t in results['tournament'].unique()}
    for t, home, away, hg, ag in results[['tournament', 'home', 'away', 'hg_90', 'ag_90']].itertuples(index=False):
        base = base_by_t[t]
        th, ta = tilts.get(home, 1.0), tilts.get(away, 1.0)
        total = hg + ag
        before.append(th * ta)
        tilts[home] = (1 - update) * th + update * (total / ta / base)
        tilts[away] = (1 - update) * ta + update * (total / th / base)
    return (tilts, np.array(before)) if history else tilts


class MatchModel:
    """Everything needed to price a match in one competition."""

    def __init__(self, ratings: dict, tilts: dict, pred: dict, lookup: LambdaLookup, split: GoalSplit = None):
        """split: needed when pred has fitted `totals` (fit_totals); it then replaces the lookup."""
        self.ratings = ratings
        self.tilts = tilts
        self.hfa = pred['hfa']
        self.spread = 400 / pred.get('scale', 400)       # Davidson scale s: rating difference x 400 / s
        self.total_goals = pred['total_goals']
        self.nu = nu_from_draw_rate(pred['draw_rate'])
        self.lookup = lookup
        self.totals = pred.get('totals')
        self.split = split

    def predict(self, home: str, away: str, neutral: bool = False, shift: float = 0.0) -> dict:
        """
        shift: extra Elo points for the home side in this match only (e.g. the stakes adjustment).
        elo_diff_adj = rating difference x spread + HFA + shift, on the 400 scale the probabilities use.
        """
        diff = self.ratings[home] - self.ratings[away]
        diff_adj = diff * self.spread + (0.0 if neutral else self.hfa) + shift
        p1, px, p2 = davidson(diff_adj, self.nu)
        th, ta = self.tilts.get(home, 1.0), self.tilts.get(away, 1.0)
        if self.totals:
            f = self.totals
            total = self.total_goals * np.exp(f['level'] + f['gap'] * abs(diff_adj) / 100) * (th * ta) ** f['tilt']
            share = self.split.share(p1 - p2, total)
            expg1, expg2 = total * share, total * (1 - share)
        else:
            expg1, expg2 = self.lookup.expg(diff_adj, self.total_goals * th * ta)
        return {'home_elo': self.ratings[home], 'away_elo': self.ratings[away],
                'elo_diff_adj': diff_adj, 'home_tilt': th, 'away_tilt': ta,
                'prob1': float(p1), 'probX': float(px), 'prob2': float(p2),
                'expg1': float(expg1), 'expg2': float(expg2)}
