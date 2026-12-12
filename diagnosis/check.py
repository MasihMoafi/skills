"""Offline checks against the actual upstream replay."""
import json
from study import TASKS, pairs, score

task = next(t for t in TASKS if t['name'] == 'gcd')
order = [1, 0]
def answer(line, test, finish='stop'):
    row = dict(text=json.dumps(dict(line=line, test=test)), finish=finish)
    return score(row, order, task)

assert answer(5, 1) == (True, True, True)
assert answer(5, 2) == (True, True, False)
assert answer(4, 1) == (True, False, True)
assert answer(5, 1, 'length') == (False, False, False)
assert answer(5, 0)[2] is False
assert answer(5, True)[0] is False
print('GCD exposes recursion on equal inputs, but the zero case passes. Wrong lines and invalid answers fail.')

seen = set()
first = []
for pair in pairs():
    base, guide = sorted(pair)
    assert base[3] == guide[3]
    assert guide[2]['messages'][0]['content'].endswith(base[2]['messages'][0]['content'])
    first.append(pair[0][0][-1])
    seen.update([base[0], guide[0]])
assert len(seen) == 560 and first.count('1') == first.count('0') == 140
print('560 unique requests and 140 pairs in each order.')

from summary import interval
assert interval([0, 0, 0]) == (0, 0)
assert interval([-1, 1]) == (-1, 1)
assert interval([3, 3]) == (3, 3)
# Check the exact binomial quantiles for one outlier. A range would have
# an extreme mean for a single outlier in a ten-program sample.
assert interval([0]*9+[10]) == (0, 3)
print('Percentile bounds checked for zero, opposing, constant and outlier effects.')

from pathlib import Path
from summary import summarize
from study import LOG
assert not LOG.exists()
try:
    summarize()
except ValueError as exc:
    assert 'Incomplete study' in str(exc)
else:
    raise AssertionError('An empty run produced a verdict')

# Recover the original case number after shuffling and exercise the full report.
with LOG.open('x') as out:
    for pair in pairs():
        for key, digest, body, order, task in pair:
            witness = next(i for i, t in enumerate(task['cases']) if t[2])
            line = task['line'] if key.endswith('/1') else 0
            text = json.dumps(dict(line=line, test=order.index(witness)+1))
            print(json.dumps(dict(key=key,digest=digest,model=body['model'],text=text,
                                  finish='stop',usage=dict(total_tokens=1),cost=0)),file=out)
summarize()
assert '0/280 (0.0%) | 280/280 (100.0%) | +100.0 | +100.0 to +100.0' in Path('Diagnosis.md').read_text()
print('Incomplete records blocked and synthetic 100 point effect recovered.')
