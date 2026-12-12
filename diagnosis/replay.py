"""Generate a public answer key without executing model-supplied code."""
import ast
import copy
import importlib
import json
from pathlib import Path
import signal
import sys
from collections.abc import Iterator

root = Path("corpus").resolve()
sys.path.insert(0, str(root))


def timeout(*_):
    raise TimeoutError


signal.signal(signal.SIGALRM, timeout)


def passes(function, args, expected):
    signal.alarm(1)
    try:
        actual = function(*copy.deepcopy(args))
        if isinstance(actual, Iterator):
            actual = list(actual)
        if function.__name__ == "sqrt":
            return abs(actual - expected) <= args[-1]
        return json.loads(json.dumps(actual)) == expected
    except Exception:
        return False
    finally:
        signal.alarm(0)


def source(folder, name):
    text = (root / folder / (name + ".py")).read_text()
    end = max(node.end_lineno for node in ast.parse(text).body if isinstance(node, ast.FunctionDef))
    return [(i, s.rstrip()) for i, s in enumerate(text.splitlines()[:end], 1)
            if s.strip() and not s.lstrip().startswith("#")]


def replay(path):
    name = path.stem
    old, new = [source(folder, name) for folder in ("python_programs", "correct_python_programs")]
    changed = [i for (i, a), (_, b) in zip(old, new) if a != b]
    if len(old) != len(new) or len(changed) != 1:
        print("Excluded", name, "ambiguous source diff")
        return
    bug, fixed = [getattr(importlib.import_module(folder + "." + name), name)
                  for folder in ("python_programs", "correct_python_programs")]
    cases = []
    for i, line in enumerate(path.read_text().splitlines(), 1):
        args, expected = json.loads(line)
        if len(json.dumps([args, expected])) > 900 or not passes(fixed, args, expected):
            print("Dropped", name, i)
            continue
        cases.append([args, expected, not passes(bug, args, expected)])
    if not any(t[2] for t in cases):
        print("Excluded", name, "no witness")
        return
    row = dict(name=name, line=changed[0], code=old, cases=cases)
    print("ORACLE", json.dumps(row), flush=True)
    return row


if __name__ == "__main__":
    keys = [replay(p) for p in sorted((root / "json_testcases").glob("*.json"))]
    valid = {row["name"]: row for row in keys if row}
    gcd = valid["gcd"]
    assert gcd["line"] == 5
    assert gcd["cases"][0] == [[17, 0], 17, False]
    assert gcd["cases"][1] == [[13, 13], 13, True]
    assert any(v[2] for v in valid["bitcount"]["cases"])
    print("Reproduced", len(valid), "of", len(keys))
