from datetime import timedelta, timezone
from time_effect_retention import _timestamp
from calendar_effect_history import displayed_timestamp


def _iso(stamp):
    return stamp.astimezone(timezone.utc).isoformat(timespec='milliseconds').replace('+00:00', 'Z')


def normalize_mage_sight_durations(effects, gnosis, tracker):
    if not isinstance(effects, list):
        return effects
    try:
        minutes = max(1, min(10, int(gnosis or 1)))
    except (ValueError, TypeError, OverflowError):
        minutes = 1
    result = []
    for effect in effects:
        if not isinstance(effect, dict) or effect.get('effect_key') != 'mage-sight' or effect.get('status') == 'expired':
            result.append(effect)
            continue
        if effect.get('mage_sight_extended') is True:
            if effect.get('tracking_mode') == 'scene' and not effect.get('expires_at'):
                result.append(effect)
            else:
                result.append({**effect, 'duration':'Scene', 'tracking_mode':'scene', 'scene_duration':True, 'expires_at':None, 'clock_review':False, 'status':'active'})
            continue
        if _timestamp(effect.get('expires_at')) is not None:
            result.append(effect)
            continue
        start = _timestamp(effect.get('started_at')) or displayed_timestamp(tracker)
        duration = str(minutes) + (' minute' if minutes == 1 else ' minutes')
        if start is None:
            result.append({**effect, 'duration':duration})
            continue
        result.append({**effect, 'duration':duration, 'started_at':_iso(start), 'expires_at':_iso(start + timedelta(minutes=minutes)), 'status':'active'})
    return result
