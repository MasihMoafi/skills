"""Summarize already collected remote trials. No network calls."""
from collections import Counter, defaultdict
from pathlib import Path
from statistics import mean
from study import LOG, MODELS, TASKS, pairs, read, score


def interval(differences):
    """Exact paired percentile bootstrap. Counts avoid Monte Carlo noise."""
    n = len(differences)
    values = Counter(differences)
    counts = Counter({0: 1})
    for _ in range(n):
        updated = Counter()
        for total, multiplicity in counts.items():
            for value, frequency in values.items():
                updated[total + value] += multiplicity * frequency
        counts = updated

    def percentile(p):
        seen = 0
        for value in sorted(counts):
            seen += counts[value]
            if seen * 1000 >= p * n**n:
                return value / n

    return percentile(25), percentile(975)


def summarize():
    rows = read()
    groups = defaultdict(list)
    totals = Counter()
    both = Counter()
    for pair in pairs():
        matches = []
        for key, _, body, order, task in sorted(pair):
            if key not in rows:
                raise ValueError(f'Incomplete study. Missing {key}')
            row = rows[key]
            if row['model'] != body['model']:
                raise ValueError('Unexpected model for ' + key)
            name, _, model, arm = key.split('/')
            valid, line, test = score(row, order, task)
            success = line and test
            stats = dict(success=success, line=line, test=test, invalid=not valid,
                         truncated=row['finish']=='length', tokens=row['usage']['total_tokens'], cost=row['cost'])
            matches.append(success)
            for group in (int(model), 'All'):
                groups[group, int(arm)].append(stats)
                totals[group, name, int(arm)] += success
        both[tuple(matches)] += 1

    report = ['# Does the debugging guide help locate bugs?', '',
              'A correct diagnosis identifies the exact changed line and chooses a published test that fails on the original program and passes after the reference fix.', '',
              '| Model | Without | With | Change in points | 95% interval in points |',
              '|---|---:|---:|---:|---:|']
    details = ['', '## Component scores and resource use', '',
               '| Model | Guide | Line | Test | Invalid | Truncated | Mean tokens | Cost |',
               '|---|---|---:|---:|---:|---:|---:|---:|']
    effects = []
    for group, label in enumerate(['Gemini 3.1 Flash Lite Preview', 'GPT OSS 120B', 'Combined']):
        if group == 2:
            group = 'All'
        successes = []
        for arm in (0, 1):
            trials = groups[group, arm]
            n = len(trials)
            s = Counter()
            for trial in trials:
                s.update(trial)
            successes.append(f"{s['success']}/{n} ({s['success']/n:.1%})")
            details.append(f"| {label} | {['Without','With'][arm]} | {s['line']} | {s['test']} | {s['invalid']} | {s['truncated']} | {s['tokens']/n:.0f} | ${s['cost']:.4f} |")
        differences = [totals[group,t['name'],1] - totals[group,t['name'],0] for t in TASKS]
        scale = 100 * len(TASKS) / n
        lo, hi = interval(differences)
        effect = mean(differences)*scale
        effects.append(effect)
        report.append(f"| {label} | {' | '.join(successes)} | {effect:+.1f} | {lo*scale:+.1f} to {hi*scale:+.1f} |")

    decision = 'Inconclusive'
    if lo > 0 and min(effects) > 0:
        decision = 'Improvement'
    elif hi < 0 and max(effects) < 0:
        decision = 'Harm'
    report += ['', f'**{decision}** under the rule fixed before inference. Across 280 pairs, only the guided answer succeeded {both[False,True]} times and only the baseline succeeded {both[True,False]} times. Both succeeded {both[True,True]} times and both failed {both[False,False]} times.',
               '', 'The interval resamples 28 whole programs, preserving both models and all five repetitions. It describes sensitivity to the program mix. Public examples may have appeared in training. This measures single-turn diagnosis, with no tool access or repair attempt.']
    report += details + ['', f"Invalid counts include truncated answers. Transport errors recorded separately: {len(LOG.read_text().splitlines())-len(rows)}. Costs cover completed responses reported by Kaggle.", '',
              '## Correct diagnoses per program', '', '| Program | Without out of 10 | With out of 10 | Reproducing tests |', '|---|---:|---:|---:|']
    for task in TASKS:
        name = task['name']
        report.append(f"| {name} | {totals['All',name,0]} | {totals['All',name,1]} | {sum(t[2] for t in task['cases'])}/{len(task['cases'])} |")
    report += ['', '[Protocol](https://github.com/MasihMoafi/skills/blob/2c81bfc/diagnosis/README.md) · [Test replay](https://github.com/MasihMoafi/skills/actions/runs/48943852086)']
    Path('Diagnosis.md').write_text('\n'.join(report)+'\n')


if __name__ == '__main__':
    summarize()
