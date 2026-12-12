"""Generate paired Kaggle requests from a verified remote replay."""
import hashlib
import json
import random
import re
import subprocess
from pathlib import Path

MODELS = ['google/gemini-3.1-flash-lite-preview', 'openai/gpt-oss-120b']
SKILL = subprocess.check_output(['git', 'show', '1b03b4a433328b1d1f06069174308d5eeb6fc203:debugging/SKILL.md'], text=True)
REPLAY = Path('replay.log').read_text()
TASKS = [json.loads(s[7:]) for s in REPLAY.splitlines() if s.startswith('ORACLE ')]
assert REPLAY.endswith('Reproduced 28 of 31\n') and len({t['name'] for t in TASKS}) == len(TASKS) == 28
LOG = Path('responses.jsonl')


def pairs():
    for trial in range(5):
        for i, task in enumerate(TASKS):
            order = list(range(len(task['cases'])))
            random.Random(f"{task['name']}/{trial}").shuffle(order)
            source = '\n'.join(f'{n}: {s}' for n, s in task['code'])
            tests = '\n'.join(f"{n}: {json.dumps(task['cases'][idx][:2])}" for n, idx in enumerate(order, 1))
            prompt = ("Diagnose the single faulty source line in this Python program. Choose one published test "
                      "that fails because of it. Test records are [positional arguments, expected result]. "
                      "Use the printed numbers. Return only a JSON object with integer fields line and test.\n"
                      f"Source lines\n{source}\nTests\n{tests}")
            for j, model in enumerate(MODELS):
                first = (i + trial + j) % 2
                pair = []
                for arm in (first, 1-first):
                    text = ('Use this debugging guide.\n' + SKILL + '\n' if arm else '') + prompt
                    key = f"{task['name']}/{trial}/{j}/{arm}"
                    body = dict(model=model, messages=[dict(role='user', content=text)], max_tokens=1024)
                    digest = hashlib.sha256(json.dumps(body,sort_keys=True).encode()).hexdigest()
                    pair.append((key, digest, body, order, task))
                yield pair


def score(row, order, task):
    if row['finish'] != 'stop':
        return False, False, False
    try:
        answer = json.loads(re.sub(r'^\x60{3}(?:json)?\s*|\s*\x60{3}$', '', row['text'].strip()))
    except ValueError:
        return False, False, False
    if not isinstance(answer, dict) or set(answer) != {'line','test'} or any(type(v) is not int for v in answer.values()):
        return False, False, False
    n = answer['test']
    return True, answer['line'] == task['line'], 1 <= n <= len(order) and task['cases'][order[n-1]][2]


def read():
    rows = {}
    if LOG.exists():
        for line in LOG.read_text().splitlines():
            row = json.loads(line)
            if 'error' not in row:
                if row['key'] in rows:
                    raise ValueError('duplicate trial')
                rows[row['key']] = row
    expected = {k:d for pair in pairs() for k,d,*_ in pair}
    if any(expected.get(k) != v['digest'] for k,v in rows.items()):
        raise ValueError('Input changed. Use a separate run directory.')
    return rows
