"""Typing mistakes in a copy of the real data must stop the run with a message that says what is wrong."""

import shutil
import sys
from pathlib import Path

import pandas as pd
import pytest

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
