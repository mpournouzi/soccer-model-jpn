"""
Loading and validating the country data folder.

Scores can be entered in two places, and either works:
  * a new row in results.csv, or
  * the hg/ag columns of a row in a league fixtures file or a cup draw file.
Rows scored in fixture/draw files are merged into the results on load (skipping any
match already present in results.csv), so nothing has to be copied around by hand.
"""

import difflib
from pathlib import Path

import numpy as np
import pandas as pd
import yaml

from .cup import cup_rounds, resolve_winners

RESULT_COLS = ['tournament', 'season', 'date', 'home', 'away', 'hg', 'ag', 'hg_90', 'ag_90']
SCORE_COLS = ['hg', 'ag', 'hg_90', 'ag_90']


class DataError(Exception):
    pass


def load_config(country_dir: Path) -> dict:
    with open(country_dir / 'config.yaml', encoding='utf-8') as f:
        cfg = yaml.safe_load(f)
    cfg['dir'] = Path(country_dir)
    cfg['season'] = str(cfg['season'])
    cfg.setdefault('aliases', {})
    cfg.setdefault('leagues', {})
    cfg.setdefault('cups', {})
    return cfg


def _read_csv(path: Path) -> pd.DataFrame:
    df = pd.read_csv(path, dtype={'season': str}, keep_default_na=True, encoding='utf-8')
    df.columns = [c.strip() for c in df.columns]
    clubs = [c for c in ('home', 'away') if c in df]
    blank = df[clubs].isna().any(axis=1) | df[clubs].astype(str).apply(lambda s: s.str.strip().eq('')).any(axis=1)
    if blank.any():
        raise DataError(f"{path.name}: a club name is missing:\n{_list_rows(df[blank])}")
    for col in clubs:
        df[col] = df[col].astype(str).str.strip()
    if 'winner' in df:
        df['winner'] = df['winner'].astype(object).map(lambda v: None if pd.isna(v) else str(v).strip() or None)
    return df


def _apply_aliases(df: pd.DataFrame, aliases: dict) -> pd.DataFrame:
    if aliases:
        for col in ('home', 'away', 'winner'):
            if col in df:
                df[col] = df[col].replace(aliases)
    return df


def _list_rows(rows: pd.DataFrame) -> str:
    """Rows with their line number in the file (header = line 1)."""
    return "\n".join(f"  line {i + 2}: " + ', '.join('' if pd.isna(v) else str(v) for v in r)
                     for i, r in zip(rows.index[:10], rows.head(10).itertuples(index=False)))


def _complete_scores(df: pd.DataFrame, where: str, required: bool = False) -> pd.DataFrame:
    """Whole-number scores; hg_90/ag_90 are only needed when they differ from the final score."""
    raw = df.copy()
    for col in SCORE_COLS:
        df[col] = pd.to_numeric(df[col], errors='coerce') if col in df else np.nan
    typed = pd.concat([raw[c].notna() & raw[c].astype(str).str.strip().ne('') if c in raw else df[c].notna()
                       for c in SCORE_COLS], axis=1, keys=SCORE_COLS)
    odd = ((df[SCORE_COLS].isna() & typed) | (df[SCORE_COLS] < 0) | (df[SCORE_COLS] % 1 > 0)
           | np.isinf(df[SCORE_COLS])).any(axis=1)
    half = (df['hg'].isna() != df['ag'].isna()) | (df['hg'].isna() & typed.any(axis=1))
    bad = raw[odd | half | (required & df['hg'].isna())]
    if len(bad):
        raise DataError(f"{where}: scores must be whole numbers, one in hg and one in ag:\n{_list_rows(bad)}")
    df['hg_90'] = df['hg_90'].fillna(df['hg'])
    df['ag_90'] = df['ag_90'].fillna(df['ag'])
    return df


def _dates(raw: pd.Series, where: str, rows: pd.DataFrame, blank_ok: bool = False) -> pd.Series:
    """YYYY-MM-DD dates; blank or TBD -> NaT where allowed."""
    text = raw.astype('string').str.strip().fillna('')
    blank = text.str.upper().isin(['', 'TBD', 'TBA', 'NAT', 'NAN'])
    out = pd.to_datetime(text.where(~blank), format='ISO8601', errors='coerce')
    bad = out.isna() & ~(blank if blank_ok else False)
    if bad.any():
        raise DataError(f"{where}: dates must look like 2027-01-31:\n{_list_rows(rows[bad])}")
    return out


def load_fixture_file(path: Path, aliases: dict) -> pd.DataFrame:
    df = _apply_aliases(_read_csv(path), aliases)
    if 'winner' in df:
        bad = df[df['winner'].notna() & df[[c for c in ('hg', 'ag') if c in df]].isna().all(axis=1)]
        if len(bad):
            raise DataError(f"{path.name}: a `winner` needs the score too:\n{_list_rows(bad)}")
    df['date'] = _dates(df['date'] if 'date' in df else pd.Series(pd.NA, df.index), path.name, df, blank_ok=True)
    df = _complete_scores(df, path.name)
    df['played'] = df['hg'].notna()
    return df


def load_results(cfg: dict) -> pd.DataFrame:
    """results.csv plus any scores entered in fixture and cup draw files."""
    base = cfg['dir']
    name = cfg.get('results', 'results.csv')
    results = _apply_aliases(_read_csv(base / name), cfg['aliases'])
    results['date'] = _dates(results['date'], name, results)
    results = _complete_scores(results, name, required=True)

    entered = []
    for lg in cfg['leagues'].values():
        fx = load_fixture_file(base / lg['fixtures'], cfg['aliases'])
        played = fx[fx['played']].copy()
        played['tournament'] = lg['tournament']
        played['season'] = cfg['season']
        entered.append(played)
    for cup in cfg['cups'].values():
        draw = load_fixture_file(base / cup['draw'], cfg['aliases'])
        labels = {r['name']: r['tournament'] for r in cup_rounds(cup)}
        played = draw[draw['played']].copy()
        played['tournament'] = played['round'].map(labels)
        played['season'] = cfg['season']
        entered.append(played)

    entered = [e for e in entered if len(e)]
    if entered:
        entered = pd.concat(entered, ignore_index=True)
        missing_date = entered['date'].isna()
        if missing_date.any():
            raise DataError("A scored fixture has no date - add the match date:\n"
                            f"{entered.loc[missing_date, ['tournament', 'home', 'away']].to_string()}")
        key = ['season', 'tournament', 'home', 'away']
        both = entered.merge(results[results['season'] == cfg['season']], on=key, suffixes=('', '_results'))
        clash = both[(both[SCORE_COLS].to_numpy() != both[[f'{c}_results' for c in SCORE_COLS]].to_numpy()).any(axis=1)]
        clash = clash[~clash.duplicated(key)]
        if len(clash):
            raise DataError(f"Two different scores for one match, in {name} and in its fixture or cup file:\n" + "\n".join(
                f"  {m.home}-{m.away}: {m.hg_results:.0f}-{m.ag_results:.0f} in {name}, {m.hg:.0f}-{m.ag:.0f} in the other"
                for m in clash.itertuples()))
        known = results[key].astype(str).agg('|'.join, axis=1)
        new_key = entered[key].astype(str).agg('|'.join, axis=1)
        entered = entered[~new_key.isin(known)]
        results = pd.concat([results, entered[RESULT_COLS]], ignore_index=True)

    for col in SCORE_COLS:
        results[col] = results[col].astype(int)
    results['season'] = results['season'].astype(str)
    return results[RESULT_COLS].sort_values('date', kind='stable').reset_index(drop=True)


def load_cup_draw(cfg: dict, cup: dict, results: pd.DataFrame) -> pd.DataFrame:
    """The cup's draw file with the scores entered in results.csv instead, and "W:<round>-<tie>" replaced by
    decided winners (repeated: a resolved tie can be played already)."""
    draw = load_fixture_file(cfg['dir'] / cup['draw'], cfg['aliases'])
    draw['tie'] = draw.get('tie', pd.Series(range(1, len(draw) + 1))).fillna(0).astype(int)
    draw['leg'] = draw['leg'].fillna(1).astype(int) if 'leg' in draw else 1
    if 'winner' not in draw:
        draw['winner'] = None
    labels = {r['name']: r['tournament'] for r in cup_rounds(cup)}
    scores = results[results['season'] == cfg['season']].drop_duplicates(['tournament', 'home', 'away'])
    scores = scores.set_index(['tournament', 'home', 'away'])[SCORE_COLS]
    while True:
        for i, row in draw[~draw['played']].iterrows():
            k = (labels.get(row['round']), row['home'], row['away'])
            if k in scores.index:
                draw.loc[i, SCORE_COLS] = scores.loc[k].astype(float).values
                draw.loc[i, 'played'] = True
        resolved = resolve_winners(draw)
        if resolved[['home', 'away']].equals(draw[['home', 'away']]):
            return draw
        draw = resolved


def load_initial_elo(cfg: dict) -> dict:
    """
    Starting ratings. A team with aliases starts from the rating of whichever of its names
    appears first in results.csv (e.g. Iraklis Thessaloniki 2013 -> shown as Iraklis 1908 later).
    """
    df = _read_csv(cfg['dir'] / cfg.get('initial_elo', 'initial_elo.csv'))
    df['team'] = df['team'].astype(str).str.strip()
    bad = df[df['team'].duplicated(keep=False) | pd.to_numeric(df['ini_elo'], errors='coerce').isna()]
    if len(bad):
        raise DataError(f"initial_elo.csv: every club needs one row with one number:\n{_list_rows(bad)}")
    ini = dict(zip(df['team'], df['ini_elo'].astype(float)))
    if cfg['aliases']:
        raw = _read_csv(cfg['dir'] / cfg.get('results', 'results.csv'))
        raw['date'] = pd.to_datetime(raw['date'], errors='coerce')
        long = pd.concat([raw[['date', 'home']].set_axis(['date', 'team'], axis=1),
                          raw[['date', 'away']].set_axis(['date', 'team'], axis=1)])
        first_seen = long.groupby('team')['date'].min()
        names = {}
        for src, dst in cfg['aliases'].items():
            names.setdefault(dst, {dst}).add(src)
        for dst, group in names.items():
            seen = [n for n in group if n in first_seen.index and n in ini]
            if seen:
                ini[dst] = ini[min(seen, key=lambda n: first_seen[n])]
    return ini


def check_team_names(names, known: set, where: str):
    """Fail loudly on unknown team names (usually a typo) and suggest the closest match."""
    unknown = sorted(set(names) - known)
    if not unknown:
        return
    lines = []
    for team in unknown:
        close = difflib.get_close_matches(team, known, n=3, cutoff=0.6)
        hint = f" - did you mean {', '.join(repr(c) for c in close)}?" if close else \
               " - if this is a new club, add it to initial_elo.csv"
        lines.append(f"  '{team}'{hint}")
    raise DataError(f"Unknown team name(s) in {where}:\n" + "\n".join(lines))


def check_alias_overlap(cfg: dict):
    """
    An alias joins one club's names. Two names are two clubs if they played each other, or if
    joining them would give the club two matches on the same day (e.g. Chania and AOX Kissamikos,
    both in the Football League 2013-17). Using both names in one season is fine (Panionios2 in
    old rows, Panionios in new ones).
    """
    if not cfg['aliases']:
        return
    raw = _read_csv(cfg['dir'] / cfg.get('results', 'results.csv'))
    raw['date'] = pd.to_datetime(raw['date'], errors='coerce')
    groups = {}
    for src, dst in cfg['aliases'].items():
        groups.setdefault(dst, {dst}).add(src)
    problems = []
    for dst, names in groups.items():
        names = sorted(names)
        dates = {n: set(raw.loc[(raw['home'] == n) | (raw['away'] == n), 'date']) for n in names}
        for i, a in enumerate(names):
            for b in names[i + 1:]:
                met = ((raw['home'] == a) & (raw['away'] == b)) | ((raw['home'] == b) & (raw['away'] == a))
                both = sorted(dates[a] & dates[b])
                if met.any():
                    problems.append(f"  '{a}' and '{b}' played each other ({raw.loc[met, 'date'].min():%Y-%m-%d})")
                elif both:
                    problems.append(f"  '{a}' and '{b}' both played on {both[0]:%Y-%m-%d}"
                                    + (f" (+{len(both) - 1} more days)" if len(both) > 1 else ''))
    if problems:
        raise DataError("Aliased names look like different clubs - remove the alias or fix the names:\n"
                        + "\n".join(problems))


def check_labels(results: pd.DataFrame, cfg: dict, today: pd.Timestamp = None):
    """Competition labels, season labels and dates that can't be right (e.g. tournament and season swapped)."""
    known = set(cfg.get('tournaments') or {})
    if known:
        odd = results.loc[~results['tournament'].isin(known), 'tournament'].astype(str)
        if len(odd):
            lines = [f"  '{label}' ({n} rows)" for label, n in odd.value_counts().head(10).items()]
            hint = 'tournament and season look swapped' if odd.str.fullmatch(r'\d{4}(-\d{2})?').any() else \
                'fix the label, or add a new competition under `tournaments` in config.yaml'
            raise DataError(f"Unknown competition label(s) in the results - {hint}:\n" + "\n".join(lines))
    bad = results[~results['season'].str.fullmatch(r'\d{4}(-\d{2})?')]
    if len(bad):
        raise DataError(f"Season labels must look like 2026-27 or 2025:\n{bad.head().to_string()}")
    split = results['season'].str.contains('-')
    month = (results['date'].dt.year - results['season'].str[:4].astype(int)) * 12 + results['date'].dt.month
    # 2026-27: July to June. 2025: January to the next January, when a cup final can still be played
    bad = results[(split & ~month.between(7, 18)) | (~split & ~month.between(1, 13))]
    if len(bad):
        raise DataError(f"Match dates outside their season:\n{bad.head().to_string()}")
    today = today or pd.Timestamp.now().normalize()
    bad = results[results['date'] > today + pd.Timedelta(days=1)]                 # a day's slack for time zones
    if len(bad):
        raise DataError(f"Results dated in the future:\n{bad.head().to_string()}")


def check_same_day(results: pd.DataFrame):
    """A club with two matches on one day: one of them has a wrong date or a wrong club."""
    side = pd.concat([results.assign(team=results['home']), results.assign(team=results['away'])])
    twice = side[side.duplicated(['team', 'date'], keep=False)]
    if len(twice):
        raise DataError("A club can't play twice in a day - fix the date or the club name:\n" + "\n".join(
            f"  {team} on {date:%Y-%m-%d}: " + ' and '.join(f"{m.home}-{m.away} {m.hg}-{m.ag}" for m in g.itertuples())
            for (date, team), g in list(twice.groupby(['date', 'team']))[:10]))


def _matches(rows: pd.DataFrame) -> str:
    return "\n".join(f"  {m.date:%Y-%m-%d} {m.home}-{m.away} {m.hg}-{m.ag}" for m in rows.head(10).itertuples())


def check_league(lg: dict, fixtures: pd.DataFrame, played: pd.DataFrame):
    """This season's results against one league's fixture list. Play-offs can carry the league's label
    (`J2 League`), so matches after the last date in the list are left alone."""
    played = played[~(played['date'] > fixtures['date'].max())]
    twice = fixtures[fixtures.duplicated(['home', 'away'], keep=False)]
    if len(twice):
        raise DataError(f"{lg['fixtures']}: the same match is listed twice:\n{_list_rows(twice)}")
    planned = {(f.home, f.away): f for f in fixtures.itertuples()}
    known = pd.Series([k in planned for k in zip(played['home'], played['away'])], index=played.index, dtype=bool)
    extra = played[played.duplicated(['home', 'away'], keep=False) | ~known]
    if len(extra):
        raise DataError(f"{lg['name']} results that don't fit {lg['fixtures']}. Entered twice, home and away swapped, or the "
                        f"wrong competition label:\n{_matches(extra)}")

    # a result far from its own fixture's date, on the date of the same clubs' unplayed match the other way round
    done = set(zip(played['home'], played['away']))
    for m in played.itertuples():
        own, other = planned[(m.home, m.away)], planned.get((m.away, m.home))
        if other is not None and (m.away, m.home) not in done and pd.notna(other.date) and pd.notna(own.date) \
                and abs((m.date - other.date).days) <= 3 < abs((m.date - own.date).days):
            raise DataError(f"{lg['name']}: {m.date:%Y-%m-%d} {m.home}-{m.away} looks like home and away are swapped: "
                            f"{lg['fixtures']} has {m.away}-{m.home} then. If the clubs did swap venues, swap the dates of "
                            "their two matches there")


def check_cup(cup: dict, draw: pd.DataFrame, season: pd.DataFrame):
    """This season's cup results: they belong to a drawn tie, and every finished tie says who went through."""
    level = "a shoot-out winner gets one extra goal in hg/ag (hg_90/ag_90 stay as they were after 90 minutes)"
    two_legs = {r['tournament'] for r in cup_rounds(cup) if int(r.get('legs', 1)) > 1}
    phase = cup.get('league_phase')
    allowed = two_legs | set(cup.get('draws_allowed') or []) | ({phase['tournament']} if phase else set())
    own = season[season['tournament'].str.startswith(cup['results_prefix'])]
    bad = own[(own['hg'] == own['ag']) & ~own['tournament'].isin(allowed)]
    named = {(m.round, m.home, m.away) for m in draw[draw['winner'].notna()].itertuples()}
    rounds_of = {}
    for r in cup_rounds(cup):
        rounds_of.setdefault(r['tournament'], []).append(r['name'])
    bad = bad[[not any((r, m.home, m.away) in named for r in rounds_of.get(m.tournament, [])) for m in bad.itertuples()]]
    if len(bad):
        raise DataError(f"{cup['name']}: a tie can't finish level - {level}:\n{_matches(bad)}")
    for r in cup['rounds']:
        ties = draw[draw['round'] == r['name']]
        drawn = {(m.home, m.away) for m in ties.itertuples()}
        if ties['date'].notna().any():
            now = own[(own['tournament'] == r['tournament']) & (own['date'] >= ties['date'].min() - pd.Timedelta(days=3))]
            now = now[~now['date'].gt(ties['date'].max() + pd.Timedelta(days=60))]
            extra = now[[k not in drawn for k in zip(now['home'], now['away'])]]
            if len(extra):
                raise DataError(f"{cup['name']} {r['name']} results without a tie in {cup['draw']} - home and away swapped, or "
                                f"the wrong label?\n{_matches(extra)}")
        for _, legs in ties.groupby('tie'):
            for m in legs[legs['winner'].notna()].itertuples():
                if m.winner not in (m.home, m.away):
                    raise DataError(f"{cup['draw']}: {r['name']} {m.home}-{m.away}: winner '{m.winner}' is not one of the two clubs")
            if len(legs) < int(r.get('legs', 1)) or not legs['played'].all():
                continue
            goals = {}
            for m in legs.itertuples():
                goals[m.home] = goals.get(m.home, 0) + m.hg
                goals[m.away] = goals.get(m.away, 0) + m.ag
            for w in legs['winner'].dropna():
                if goals[w] < max(goals.values()):
                    raise DataError(f"{cup['draw']}: {r['name']} {legs.iloc[0]['home']}-{legs.iloc[0]['away']}: winner '{w}' lost on "
                                    "the score - fix the score or `winner`")
            if len(set(goals.values())) == 1 and not legs['winner'].notna().any():
                last = legs.sort_values('leg').iloc[-1]
                raise DataError(f"{cup['name']} {r['name']} {last['home']}-{last['away']}: the tie finished level - {level}")


def validate(results: pd.DataFrame, initial_elo: dict, cfg: dict):
    check_labels(results, cfg)
    check_alias_overlap(cfg)
    known = set(initial_elo)
    check_team_names(pd.concat([results['home'], results['away']]), known, 'results')
    check_same_day(results)
    bad = results[(results['hg_90'] > results['hg']) | (results['ag_90'] > results['ag'])]
    if len(bad):
        raise DataError(f"hg_90/ag_90 cannot exceed the final score:\n{bad.to_string()}")
    bad = results[(results['hg_90'] != results['ag_90']) & ((results['hg_90'] != results['hg']) | (results['ag_90'] != results['ag']))]
    two_legs = {r['tournament'] for cup in cfg['cups'].values() for r in cup_rounds(cup) if int(r.get('legs', 1)) > 1}
    bad = bad[(bad['season'] == cfg['season']) & ~bad['tournament'].isin(two_legs)]        # level on aggregate is possible there
    if len(bad):
        raise DataError(f"Extra time or penalties need a level score after 90 minutes (hg_90 = ag_90):\n{bad.to_string()}")
    season = results[results['season'] == cfg['season']]
    for lg in cfg['leagues'].values():
        fx = load_fixture_file(cfg['dir'] / lg['fixtures'], cfg['aliases'])
        check_team_names(pd.concat([fx['home'], fx['away']]), known, lg['fixtures'])
        check_league(lg, fx, season[season['tournament'] == lg['tournament']])
    for cup in cfg['cups'].values():
        draw = load_cup_draw(cfg, cup, results)
        names = pd.concat([draw['home'], draw['away']])
        check_team_names(names[~names.str.startswith('W:')], known, cup['draw'])
        entrants = [t for r in cup['rounds'] for t in (r.get('entrants') or [])]
        check_team_names(entrants, known, f"{cup['name']} entrants in config.yaml")
        check_cup(cup, draw, season)
