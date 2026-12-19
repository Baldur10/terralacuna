from datetime import datetime, timezone
from copy import deepcopy
from packages.gaps.facets import gap
from packages.contracts.contracts import check

_LIMITS = (
    'No mortality, closure, safety or causation. '
    'The comparison is unavailable because a required module is missing or quarantined.'
)

def _clock(reg):
    stamp = getattr(reg, 'discovered_at', None)
    if isinstance(stamp, str) and stamp:
        return stamp
    return datetime.now(timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ')

def _listed(reg, key):
    quarantined = getattr(reg, 'quarantined', None) or {}
    if key in quarantined:
        return True
    for entry in quarantined.values():
        if key in (entry.get('layers') or ()):
            return True
    return False

def _when(reg, left, right):
    for key in (left, right):
        installed = reg.modules.get(key)
        if installed and installed[0].get('start'):
            return installed[0]['start']
    return _clock(reg)

def _unavailable(reg, rule, left, right, run, reason):
    if reason in ('missing_module', 'quarantined') or rule not in reg.modules:
        limits = _LIMITS
    else:
        limits = reg.modules[rule][0].get('limits') or 'No mortality, closure, safety or causation.'
    edge = dict(
        id=f'{run}.{rule}.unavailable', type='Edge', version='1.0.0', revision='1',
        ruleRef=rule, endpoints=[left, right], anchor='unavailable', status='unavailable',
        metrics=None, numerator=None, denominator=None, reason=reason, evidence=['registry'],
        runRef=run, limits=limits)
    card = gap(edge, 'relational', _when(reg, left, right))
    card['status'] = 'unavailable'
    card['impact'] = 'This anchor has no comparison and other cases stay readable.'
    batch = [edge, card]
    if check(batch + reg.history):
        raise ValueError('invalid_or_repeated_output')
    reg.history.extend(deepcopy(batch))
    return batch

def _read(read):
    produced = read()
    if isinstance(produced, dict) and produced.get('status') == 'unavailable':
        reason = produced.get('reason')
        if not isinstance(reason, str) or not reason:
            reason = 'unavailable'
        return None, reason
    return produced, None

def join(reg, rule, left, right, run):
    missing = [key for key in (rule, left, right) if key not in reg.modules]
    if missing:
        reason = 'quarantined' if any(_listed(reg, key) for key in missing) else 'missing_module'
        return _unavailable(reg, rule, left, right, run, reason)
    spec, fn, _ = reg.modules[rule]
    a, read_a, _ = reg.modules[left]
    b, read_b, _ = reg.modules[right]
    # An unread cell grid is unavailable before interval parsing. Archival
    # layers keep "per-pass" bounds, which are not sensing times.
    left_pairs, left_reason = _read(read_a)
    if left_reason:
        return _unavailable(reg, rule, left, right, run, left_reason)
    right_pairs, right_reason = _read(read_b)
    if right_reason:
        return _unavailable(reg, rule, left, right, run, right_reason)
    def interval(x):
        start, end = [datetime.fromisoformat(x[k]) for k in ('start', 'end')]
        if not start.tzinfo or not end.tzinfo or end < start:
            raise ValueError('bad_interval')
        return start, end
    x, y = interval(a), interval(b)
    mismatch = next((why for bad, why in [
        (spec['inputs'] != [a['kind'], b['kind']], 'semantic'),
        (a['crs'] != b['crs'], 'spatial'), (a['resolution'] != b['resolution'], 'resolution'),
        (x[1] < y[0] or y[1] < x[0], 'temporal')] if bad), None)
    def index(pairs):
        out = {}
        for key, value in pairs:
            if key in out and out[key] != value:
                raise ValueError('conflicting_anchor')
            out[key] = value
        return out
    target = {} if mismatch else index(right_pairs)
    batch = []
    for i, (anchor, value) in enumerate(index(left_pairs).items()):
        # An anchor the other side did not read stays "spatial". That is the
        # reason the synthetic atlas already publishes for a short layer.
        reason = mismatch or ('spatial' if anchor not in target else None)
        metric = None
        if not reason:
            metric, reason = fn(value, target[anchor])
        refs = [left, right, rule]
        edge = dict(id=f'{run}.{rule}.{i}', type='Edge', version='1.0.0', revision='1',
            ruleRef=rule, endpoints=[left, right], anchor=anchor, status='unmatched' if reason else 'matched',
            metrics=metric, numerator=None, denominator=None, reason=reason or 'aligned', evidence=refs,
            runRef=run, limits=spec['limits'], target=None if reason else anchor,
            revisions=[reg.modules[k][0]['revision'] for k in refs])
        batch.append(edge)
        if reason:
            batch.append(gap(edge, reason, a['start']))
    if check(batch + reg.history):
        raise ValueError('invalid_or_repeated_output')
    reg.history.extend(deepcopy(batch))
    return batch
