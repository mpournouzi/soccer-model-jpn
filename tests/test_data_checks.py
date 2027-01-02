"""Typing mistakes in a copy of the real data must stop the run with a message that says what is wrong."""

import shutil
import sys
from pathlib import Path

import numpy as np
import pandas as pd
import pytest
import yaml

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from soccermodel.data import DataError, check_cup, check_labels, load_config, load_initial_elo, load_results, validate  # noqa: E402


@pytest.fixture
def country(tmp_path):
    return Path(shutil.copytree(ROOT / 'data' / 'japan', tmp_path / 'japan', ignore=shutil.ignore_patterns('odds')))


def check(folder):
    cfg = load_config(folder)
    results = load_results(cfg)
    validate(results, load_initial_elo(cfg), cfg)
    return results


def add(folder, *rows):
    with open(folder / 'results.csv', 'a', encoding='utf-8', newline='') as f:
        f.write(''.join(r + '\n' for r in rows))


def last(folder, tournament, n=1):
    """The n-th last result of a competition this season, as text columns."""
    r = pd.read_csv(folder / 'results.csv', dtype=str)
    return r[(r['tournament'] == tournament) & (r['season'] == '2026-27')].iloc[-n]


def row(m, **changes):
    m = {**m.to_dict(), **changes}
    return ','.join(m[c] for c in ('tournament', 'season', 'date', 'home', 'away', 'hg', 'ag', 'hg_90', 'ag_90'))


def replace(folder, old, new):
    p = folder / 'results.csv'
    text = p.read_text(encoding='utf-8')
    assert old in text
    p.write_text(text.replace(old, new), encoding='utf-8')


def test_real_data_passes(country):
    assert len(check(country)) > 18000


# name -> (the changes to one J1 result, what the message must say)
MISTAKES = {
    'unknown club': ({'home': 'Kawasaki Frontal'}, 'did you mean'),
    'unknown label': ({'tournament': 'J1 Leage'}, 'Unknown competition label'),
    'columns swapped': ({'tournament': '2026-27', 'season': 'J1 League'}, 'look swapped'),
    'wrong year': ({'date': '2025-12-19'}, 'outside their season'),
    'future date': ({'date': '2027-06-05'}, 'in the future'),
    'day and month style': ({'date': '19/12/2026'}, 'dates must look like'),
    'half a score': ({'ag': ''}, 'whole numbers'),
    'letter in a score': ({'hg': 'O', 'hg_90': 'O'}, 'whole numbers'),
    'wrong league': ({'tournament': 'J2 League'}, "don't fit"),
    '90-minute score too high': ({'hg_90': '9'}, 'cannot exceed'),
    'extra time after a decided match': ({'hg': '9'}, 'level score after 90 minutes'),
}


@pytest.mark.parametrize('name', MISTAKES)
def test_mistake_in_a_league_result_is_refused(country, name):
    changes, message = MISTAKES[name]
    m = last(country, 'J1 League')
    if name == 'extra time after a decided match':
        changes = {**changes, 'hg_90': '3', 'ag': '1', 'ag_90': '1'}
    replace(country, row(m), row(m, **changes))
    with pytest.raises(DataError, match=message):
        check(country)


def test_result_entered_twice_is_refused(country):
    add(country, row(last(country, 'J1 League'), date='2026-12-21'))
    with pytest.raises(DataError, match="don't fit"):
        check(country)


def test_club_playing_twice_in_a_day_is_refused(country):
    a, b = last(country, 'J2 League'), last(country, 'J2 League', 2)
    replace(country, row(a), row(a, home=b['home']))
    with pytest.raises(DataError, match='twice in a day'):
        check(country)


def test_home_and_away_swapped_is_refused(country):
    fx = pd.read_csv(country / 'fixtures' / 'j1_2026-27.csv', dtype=str)
    r = pd.read_csv(country / 'results.csv', dtype=str)
    played = r[(r['tournament'] == 'J1 League') & (r['season'] == '2026-27')]
    pairs = set(zip(played['home'], played['away']))
    m = next(m for _, m in played[::-1].iterrows() if (m['away'], m['home']) not in pairs)
    assert ((fx['home'] == m['away']) & (fx['away'] == m['home'])).any()
    replace(country, row(m), row(m, home=m['away'], away=m['home'], hg=m['ag'], ag=m['hg'], hg_90=m['ag_90'], ag_90=m['hg_90']))
    with pytest.raises(DataError, match='swapped'):
        check(country)


def test_two_scores_for_one_match_are_refused(country):
    m = last(country, 'J1 League')
    p = country / 'fixtures' / 'j1_2026-27.csv'
    fx = pd.read_csv(p, dtype=str)
    k = (fx['home'] == m['home']) & (fx['away'] == m['away'])
    fx.loc[k, ['hg', 'ag']] = [m['hg'], m['ag']]
    fx.to_csv(p, index=False)
    check(country)                                                    # the same score in both places is fine
    fx.loc[k, ['hg', 'ag']] = ['8', '0']
    fx.to_csv(p, index=False)
    with pytest.raises(DataError, match='Two different scores'):
        check(country)


def test_level_cup_tie_is_refused_until_the_winner_gets_a_goal(country):
    m = last(country, 'Emperor Cup R16')
    level = {'hg': '1', 'ag': '1', 'hg_90': '1', 'ag_90': '1'}
    replace(country, row(m), row(m, **level))
    with pytest.raises(DataError, match='shoot-out winner gets one extra goal'):
        check(country)


def test_cup_result_with_home_and_away_swapped_is_refused(country):
    m = last(country, 'Emperor Cup R16')
    replace(country, row(m), row(m, home=m['away'], away=m['home']))
    with pytest.raises(DataError, match='without a tie'):
        check(country)


def test_cup_winner_who_lost_and_blank_club_are_refused(country):
    draw = pd.DataFrame([{'round': 'F', 'tie': 1, 'leg': 1, 'date': pd.Timestamp('2027-01-01'), 'home': 'A', 'away': 'B', 'hg': 3, 'ag': 1,
                          'winner': 'B', 'played': True}])
    cup = {'name': 'Cup', 'draw': 'cup.csv', 'results_prefix': 'Cup', 'rounds': [{'name': 'F', 'tournament': 'Cup F'}]}
    none = pd.DataFrame(columns=['tournament', 'home', 'away', 'hg', 'ag', 'date'])
    with pytest.raises(DataError, match="winner 'B' lost on the score"):
        check_cup(cup, draw, none)
    check_cup(cup, draw.assign(winner='A'), none)
    check_cup(cup, draw.assign(hg=1), none)                                     # level: the shoot-out winner can be either
    m = last(country, 'J1 League')
    replace(country, row(m), row(m, home=''))
    with pytest.raises(DataError, match='club name is missing'):
        check(country)
    replace(country, row(m, home=''), row(m, hg='inf'))
    with pytest.raises(DataError, match='whole numbers'):
        check(country)


def test_finished_league_does_not_stop_the_update(tmp_path, monkeypatch):
    """A league with nothing left to play is still written out, and its last matches are scored."""
    from soccermodel import data, pipeline
    from soccermodel.odds_shadow import odds_shadow
    from soccermodel.shadow import KEY, PROBS, shadow
    monkeypatch.setattr(data, 'check_labels', lambda *a: None)                  # the scores below are dated in the future
    folder, out = Path(shutil.copytree(ROOT / 'data' / 'japan', tmp_path / 'japan')), tmp_path / 'out'
    config = yaml.safe_load((folder / 'config.yaml').read_text(encoding='utf-8'))
    config.update(leagues={'j1': config['leagues']['j1']}, cups={})
    config['simulation']['rating_error'] = {'J1 League': 80}
    config['odds_shadow']['targets'] = {'j1': config['odds_shadow']['targets']['j1']}
    config['odds_shadow']['state_tournaments'] = {'J1 League': 'j1'}
    (folder / 'config.yaml').write_text(yaml.safe_dump(config, allow_unicode=True), encoding='utf-8')
    path = folder / config['leagues']['j1']['fixtures']
    fx, results = pd.read_csv(path), load_results(load_config(folder))
    season = results[(results['season'] == '2026-27') & (results['tournament'] == config['leagues']['j1']['tournament'])]
    played = set(zip(season['home'], season['away']))
    for i in fx.index[fx['hg'].isna() & np.array([k not in played for k in zip(fx['home'], fx['away'])])]:
        fx.loc[i, ['hg', 'ag']] = [1, 0]
    fx.to_csv(path, index=False)
    done = pipeline.update(folder, out, n_sims=50, log=lambda m: None)['leagues']['j1']
    assert done['remaining'] == 0 and set(done['outrights']['Winner %']) == {0.0, 100.0}
    m = season.iloc[-1]
    log = {**dict(zip(KEY, ('j1', f"{m['date']:%Y-%m-%d}", m['home'], m['away']))), 'last_run': '2026-08-01 09:00', 'first_run': '2026-08-01 09:00'}
    for side in ('live', 'shadow'):
        log |= {f'{p}_{side}': v for p, v in zip(PROBS, (.4, .3, .3))}
    for name, run in (('shadow', lambda: shadow(folder, out, n_sims=50, log=lambda m: None)),
                      ('odds_shadow', lambda: odds_shadow(folder, out, log=lambda m: None))):
        (out / name).mkdir()
        pd.DataFrame([log]).to_csv(out / name / 'log.csv', index=False)
        run()
        assert pd.read_csv(out / name / 'prices.csv').empty and pd.read_csv(out / name / 'score.csv')['matches'].iloc[0] == 1

    # a prediction left over from before its result was entered is skipped, also when it is the only one
    left = {'date': log['date'], 'home': m['home'], 'away': m['away'], **dict(zip(PROBS, (.4, .3, .3))), 'odds1': 2.3, 'oddsX': 3.1, 'odds2': 3.1}
    pd.DataFrame([left]).to_csv(out / 'j1' / 'predictions.csv', index=False)
    odds_shadow(folder, out, log=lambda m: None)
    assert pd.read_csv(out / 'odds_shadow' / 'prices.csv').empty and pd.read_csv(out / 'odds_shadow' / 'score.csv')['matches'].iloc[0] == 1


def test_settings_that_would_silently_spoil_a_forecast_are_refused():
    from soccermodel.league import PairSampler, league_table, simulate_season
    from soccermodel.pipeline import settled_teams
    with pytest.raises(ValueError, match='share of the simulations'):
        settled_teams(pd.DataFrame({'team': ['A'], 'Winner %': [50.0]}), {'A': 1.0}, {'decided': 5})
    teams = list('ABCD')
    table = league_table(pd.DataFrame(columns=['home', 'away', 'hg', 'ag']), teams)
    with pytest.raises(ValueError, match='exactly once'):
        simulate_season(table, pd.DataFrame(), 10, np.random.default_rng(0), phases=[{'name': 'Top', 'positions': [1, 2]}],
                        sampler=PairSampler(teams, None))


def test_club_listed_twice_in_the_starting_ratings_is_refused(country):
    p = country / 'initial_elo.csv'
    lines = p.read_text(encoding='utf-8').rstrip('\n').split('\n')
    p.write_text('\n'.join(lines + [lines[1]]) + '\n', encoding='utf-8')
    with pytest.raises(DataError, match='one row with one number'):
        check(country)


def test_seasons_accept_january_cup_finals_and_play_offs_after_the_season():
    cfg = {'tournaments': {'Emperor Cup Final': {}, 'J2 League': {}}}
    ok = pd.DataFrame({'tournament': 'Emperor Cup Final', 'season': ['2020', '2026-27'],
                       'date': pd.to_datetime(['2021-01-01', '2027-01-01'])})
    check_labels(ok, cfg, today=pd.Timestamp('2027-01-02'))
    from soccermodel.data import check_league
    fx = pd.DataFrame({'date': pd.to_datetime(['2027-02-01', '2027-06-06']), 'home': ['A', 'B'], 'away': ['B', 'A']})
    played = fx.assign(hg=1, ag=0)
    play_off = pd.DataFrame({'date': pd.to_datetime(['2027-06-13']), 'home': ['A'], 'away': ['B'], 'hg': [2], 'ag': [1]})
    check_league({'name': 'J2', 'fixtures': 'j2.csv'}, fx, pd.concat([played, play_off], ignore_index=True))


def test_two_legged_ties_may_have_level_legs_but_not_a_level_total():
    cup = {'name': 'Cup', 'draw': 'cup.csv', 'results_prefix': 'Cup', 'rounds': [{'name': 'QF', 'tournament': 'Cup QF', 'legs': 2}]}
    draw = pd.DataFrame({'round': 'QF', 'tie': 1, 'leg': [1, 2], 'date': pd.to_datetime(['2026-11-11', '2026-11-15']),
                         'home': ['A', 'B'], 'away': ['B', 'A'], 'hg': [1.0, 0.0], 'ag': [1.0, 1.0], 'played': True, 'winner': None})
    season = draw[['date', 'home', 'away', 'hg', 'ag']].assign(tournament='Cup QF')
    check_cup(cup, draw, season)
    with pytest.raises(DataError, match='finished level'):
        check_cup(cup, draw.assign(ag=[1.0, 0.0]), season)
