---
name: skills
type: reusable AI-agent workflows for developers using SKILL.md-compatible assistants
---

<div align="center">

# Skills for coding agents

**Teach your agent a technique once. Reuse it across projects.**

18 skills for Codex, Claude Code, Elpis and other agents that read `SKILL.md`.

[![Skills](https://img.shields.io/badge/skills-18-orange?style=flat-square)](#available-skills)
[![Install](https://img.shields.io/badge/install-npx%20skills-brightgreen?style=flat-square)](#quick-start)
[![Format](https://img.shields.io/badge/format-SKILL.md-blue?style=flat-square)](#how-it-works)
[![License](https://img.shields.io/badge/license-MIT-blue?style=flat-square)](LICENSE)
[![Last commit](https://img.shields.io/github/last-commit/MasihMoafi/skills?style=flat-square&color=lightgrey)](https://github.com/MasihMoafi/skills/commits/main)
[![skills.sh](https://skills.sh/MasihMoafi/skills)](https://skills.sh/MasihMoafi/skills)

[Install](#quick-start) · [Browse skills](#available-skills) · [Benchmark](#debugging-benchmark) · [Paired results](assets/diagnosis.csv)

</div>

A skill is a set of instructions you can inspect and change. Use [`logo`](logo/SKILL.md) to trace a drawing into vector paths or [`debugging`](debugging/SKILL.md) to isolate a failure before editing code.

How much does a skill help? We tested the debugging guide on seven models.

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/diagnosis-dark.svg">
  <img src="assets/diagnosis-light.svg" width="800" alt="Change in diagnosis accuracy across seven models ranges from minus 10.7 to plus 6.4 percentage points. Six of seven intervals include zero.">
</picture>

**Neither study established a consistent improvement.** The [results](#debugging-benchmark) show why the answer limit matters.

## Quick start

Install the debugging skill for your coding agent.

```bash
npx skills add MasihMoafi/skills --skill debugging
```

In an agent that supports slash commands, try this in a project with a failing test.

```text
/debugging The checkout test fails only after the date tests. Reproduce it and isolate the cause before editing code.
```

Look for a comparison of the test running alone and after the date tests. The agent should show which observation supports its diagnosis.

For another workflow, replace `debugging` with a name from the [catalog](#available-skills).

## How it works

Each skill lives in a folder with a `SKILL.md` file. Some skills include scripts or examples. How you invoke a skill depends on your agent.

| When you need to… | Try | What the agent does |
|---|---|---|
| Turn a drawing into an icon | [`logo`](logo/SKILL.md) | Draws a concrete subject, traces the chosen image and checks the paths at icon size. |
| Check a desktop app | [`app-control`](app-control/SKILL.md) | Inspects the window, clicks a control and checks what changed. |
| Review a test suite | [`test-audit`](test-audit/SKILL.md) | Identifies the failure each test catches and flags duplicate coverage. |

<details>
<summary>See the skills in Elpis</summary>

<img src="elpis-skills.png" alt="Skill selection in Elpis" width="650">

</details>

## Debugging benchmark

We gave seven models the same 28 Python programs from [QuixBugs](https://github.com/jkoppel/QuixBugs/tree/4257f44b0ff1181dedaedee6a447e133219fcebf). Each model saw each program five times with the [tested debugging guide](https://github.com/MasihMoafi/skills/blob/1b03b4a433328b1d1f06069174308d5eeb6fc203/debugging/SKILL.md) and five times without it. That gave us **980 matched pairs** on Kaggle Benchmarks.

A correct answer had to identify the exact line the reference fix changed and choose a test that failed before the fix and passed afterward. We [ran the tests on GitHub Actions](https://github.com/MasihMoafi/skills/actions/runs/48943852086). The models saw the code, test inputs and expected outputs. They had one reply, no tools and a limit of 1,024 tokens.

| Study | Model | Without skill | With skill | Change in points | 95% interval |
|---|---|---:|---:|---:|---:|
| Original | Gemini 3.1 Flash Lite Preview | 58.6% | 60.7% | +2.1 | −5.0 to +9.3 |
| Original | GPT OSS 120B | 61.4% | 65.0% | +3.6 | −4.3 to +10.7 |
| **Original** | **Both models** | **60.0%** | **62.9%** | **+2.9** | **−2.5 to +8.2** |
| Extension | Claude Sonnet 5 | 44.3% | 50.0% | +5.7 | −2.1 to +14.3 |
| Extension | Gemini 3.6 Flash | 76.4% | 65.7% | −10.7 | −21.4 to −0.7 |
| Extension | GPT-5.4 Nano | 28.6% | 25.7% | −2.9 | −10.7 to +4.3 |
| Extension | Gemini 3 Flash Preview | 82.1% | 74.3% | −7.9 | −17.1 to +1.4 |
| Extension | Gemini 3.5 Flash Lite | 42.1% | 48.6% | +6.4 | −1.4 to +15.7 |
| **Extension** | **Five models** | **54.7%** | **52.9%** | **−1.9** | **−5.7 to +1.9** |

The intervals show how the estimates vary when we resample whole programs, keeping each program's models and repetitions together. Both study intervals include zero. Treat individual model results as exploratory.

### How much did the answer limit matter?

We counted cut-off answers as failures. Claude Sonnet 5 hit the limit on 138 of 280 replies. We repeated the first set of 28 pairs for Claude and Gemini 3.6 Flash with a 4,096-token limit.

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/answer-limit-dark.svg">
  <img src="assets/answer-limit-light.svg" width="800" alt="With the higher limit, Claude scored 22 without the skill and 23 with it. Gemini scored 27 in both conditions, out of 28.">
</picture>

On that subset, Gemini's six-answer gap disappeared. Claude went from one fewer correct answer with the skill to one more. This follow-up covers one repetition. It leaves open how well an agent can use the guide to reproduce a failure, test a hypothesis and verify a repair.

<details>
<summary>Inspect the data and scoring method</summary>

- [Download the paired outcomes](assets/diagnosis.csv). Each row records one comparison. A 1 means the named outcome occurred. The `budget` rows cover the 56 extra pairs and stay out of the main table.
- [Read the protocol and scorer](https://github.com/MasihMoafi/skills/tree/cbf0503d50208ba27b989a7ffaa7fe636cb7f32c/diagnosis). Three of 31 programs lacked a unique changed line. We excluded them before querying the models.
- The extension kept the same tasks and scoring rules. Each model had equal weight within its study. Three of the five additional models belong to the same family. The models may have encountered these public programs during training.
- The results apply to the linked revision of `debugging`. This benchmark covers only the debugging skill.

</details>

## Available skills

- **[`app-control`](app-control/SKILL.md)**. Drive an Electron app through its Chromium DevTools port the way its user does: see, click, type, and check.
- **[`artifact`](artifact/SKILL.md)**. Handling rules for PDFs, HTML reports, slides, LaTeX/XeLaTeX documents, and formula rendering.
- **[`clean-system`](clean-system/SKILL.md)**. Review disk use and clear old agent logs. Read the cleanup rules before running it.
- **[`contribution-checklist`](contribution-checklist/SKILL.md)**. Check a contributor issue or call for participation for a clear ask, a starting point, and mentoring.
- **[`debugging`](debugging/SKILL.md)**. Root cause before any fix: reproduce, check the environment, one hypothesis at a time, stop after three failed fixes.
- **[`doc-style`](doc-style/SKILL.md)**. Evidence-first README, specification, and launch-writing standard, with an audit mode for AI self-talk and stale claims.
- **[`experiment-workflow`](experiment-workflow/SKILL.md)**. Variable-isolated experiment workflow with explicit hypotheses and stress tests.
- **[`first-principles`](first-principles/SKILL.md)**. Engineering simplification workflow: question, delete, simplify, accelerate, automate.
- **[`latex-authoring`](latex-authoring/SKILL.md)**. Writing, structuring, and compiling LaTeX papers and technical reports.
- **[`logo`](logo/SKILL.md)**. Image-first visual assets: generate with the image tool, then keep the chosen artwork as real SVG paths.
- **[`multi-agent`](multi-agent/SKILL.md)**. Multi-agent dispatch protocol: one task, one branch, one worktree, and coordinator integration.
- **[`product-design`](product-design/SKILL.md)**. Product architecture, user-flow design, stack selection, and frontend-first execution planning.
- **[`project-docs`](project-docs/SKILL.md)**. The per-project agent docs (rules, feature map, folder map, vision, current state): one job and one home each.
- **[`reference-driven-product`](reference-driven-product/SKILL.md)**. Improve or rebuild a product from a reference app, screenshots, user feedback, or open-source alternatives.
- **[`spec`](spec/SKILL.md)**. Spec-driven development: acceptance criteria, verification trust, and task importance versus difficulty, written before code.
- **[`tdd`](tdd/SKILL.md)**. Write a failing behavior test, implement the change, and refactor with focused checks.
- **[`test-audit`](test-audit/SKILL.md)**. Authoring gate for new tests and an audit that removes low-value, implementation-coupled, or duplicate tests.
- **[`word-farsi-docx`](word-farsi-docx/SKILL.md)**. Producing clean Word-native Persian (B Nazanin) `.docx` output without breaking formatting.

## Current state

You can inspect each skill before installing it. Some workflows depend on companion skills or external tools. We have yet to test behavior across all supported agents.

To check the tracked skills against the catalog, run the validator from the repository root.

```bash
python3 scripts/validate_public_skills.py
```

<!-- more-projects:start -->
## More projects

- [Elpis](https://github.com/MasihMoafi/Elpis): a coding agent for the terminal and desktop, with explicit context control
- [Rustidian](https://github.com/MasihMoafi/rustidian): a native Markdown notebook for Linux that opens Obsidian-format vaults
- [rag-mcp](https://github.com/MasihMoafi/rag-mcp): local hybrid search over your documents, as a CLI and MCP server
- [WhisperType](https://github.com/MasihMoafi/WhisperType): local voice input for developers
- [Read Aloud](https://github.com/MasihMoafi/read-aloud): select text, press Super+R, hear it in a local voice
- [Love Spot](https://github.com/MasihMoafi/love-spot): a shared drawing board where characters talk, draw and compete with you
- [SVG Studio](https://svg.masihmoafi.com): high-quality image vectorization
- [Pin](https://github.com/MasihMoafi/pin): an always-on-top priority note, saved as plain Markdown
- [Clocki](https://github.com/MasihMoafi/clocki): a floating desktop timer for tracking focus hours

All of them: [masihmoafi.com](https://masihmoafi.com/projects)
<!-- more-projects:end -->
