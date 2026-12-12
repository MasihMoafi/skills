# Does the debugging skill improve fault diagnosis?

Protocol fixed before scored requests. This measures a narrow skill in a single turn. It cannot measure debugging with tools, patch quality or improvement across all skills.

1. Reproduce every QuixBugs Python program with published line-delimited JSON cases at the revision pinned in the workflow. Include a program when the reference differs on exactly one executable source line after stripping comments, blank lines and trailing documentation, and at least one test passes on the reference and fails on the original. Drop cases the reference fails, or whose serialized arguments and output exceed 900 characters. Report exclusions. Compare JSON values, normalize iterators to lists and allow the published square root tolerance. Count exceptions and a one second timeout as failures on the buggy version. Confirm outcomes remotely before inference.
2. Use the same numbered source and public cases in both conditions. Only one gets debugging/SKILL.md at 1b03b4a. No solution, fault line, observed results or previous replies in either request. Use five pairs per program per model, alternating which condition goes first and counterbalancing across programs. Shuffle test order within each pair. Gemini 3.1 Flash Lite Preview and GPT OSS 120B via Kaggle Benchmarks. One response per arm, 1024 generated tokens maximum, provider sampling defaults.
3. Primary outcome is the fraction with both the exact reference line and a reproducing test. Score invalid or truncated answers zero. Also report each component, tokens and provider cost. Transport failures are missing, never wrong answers. Keep all completed responses. Block incomplete comparisons. Freeze inputs by digest, resume without repeating accepted responses and stop at a conservative credit limit. Use a single writer.
4. Weight programs equally. Average repeats within program, then average the two models equally. Report the paired percentage point difference and a 95% interval by resampling whole programs together across models. Call improvement only when both model differences are positive and the combined lower bound exceeds zero. Reverse the signs for harm. Otherwise inconclusive. The interval describes sensitivity to task composition, not all debugging work. Public programs may be memorized. Authors and judges in the earlier pilot do not select tests or assign scores here.

## Reproduction

Use a fresh directory inside this checkout. GitHub Actions runs the pinned upstream code and offline checks on the work branch. For the original input, run the following in Bash with authenticated GitHub and Kaggle command line tools. The inference step spends Kaggle credits. The workflow never receives credentials or model responses from the experiment.

```bash
set -eo pipefail
mkdir diagnosis-run && cd diagnosis-run
gh run view 48943852086 --log | sed -nE 's/^.*Z (ORACLE |Excluded |Dropped |Reproduced )/\1/p' > replay.log
python3 ../diagnosis/run.py
python3 ../diagnosis/summary.py
```

If logs expire, reproduce the input in the pinned workflow and use its run number. Responses and their request digests stay in responses.jsonl. Interrupted runs resume there. Use Python 3.13 with kaggle 2.2.4 and requests. The runner stops submitting calls at $1.80 in observed charges. Concurrent requests and unreported transport failures can add cost. The score accepts JSON inside a Markdown code fence. Truncated replies always count as incorrect. The percentile calculation enumerates the bootstrap sum distribution exactly.

Source and test cases come from [QuixBugs](https://github.com/jkoppel/QuixBugs). The workflow uses the upstream source directly.
