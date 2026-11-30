from pathlib import Path
import sys
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from mage_sight_duration import normalize_mage_sight_durations
from calendar_effect_history import retain_spell_history

CLOCK = {'date':'1607-01-17', 'time':'13:08'}
SIGHT = {'id':1, 'effect_key':'mage-sight', 'started_at':'1607-01-17T13:05:00Z'}


def test_legacy_activation_keeps_start_and_gets_gnosis_deadline():
    effect = normalize_mage_sight_durations([SIGHT], 4, CLOCK)[0]
    assert effect['expires_at'] == '1607-01-17T13:09:00.000Z'
    assert retain_spell_history([effect], {**CLOCK,'time':'13:09'})[0]['status'] == 'expired'
    assert retain_spell_history([{**effect,'status':'expired'}], CLOCK)[0]['status'] == 'active'
    assert normalize_mage_sight_durations([effect], 8, CLOCK) == [effect]


def test_legacy_extended_sight_is_scene_effect_and_does_not_change_other_spells():
    other = {'id':2, 'duration':'1 hour'}
    result = normalize_mage_sight_durations([{**SIGHT,'mage_sight_extended':True},other],4,CLOCK)
    assert result[0]['tracking_mode'] == 'scene' and result[0]['expires_at'] is None
    assert result[1] == other
    assert normalize_mage_sight_durations(result,4,CLOCK) == result


def test_legacy_without_start_uses_selected_clock_or_stays_untracked():
    bare = {'id':3,'effect_key':'mage-sight'}
    assert normalize_mage_sight_durations([bare],4,CLOCK)[0]['started_at'] == '1607-01-17T13:08:00.000Z'
    assert 'expires_at' not in normalize_mage_sight_durations([bare],4,{})[0]
