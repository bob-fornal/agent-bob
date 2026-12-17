# agent-bob

Personal collection of [Claude Code](https://claude.com/claude-code) skills. A skill is a `SKILL.md` file (plus optional reference docs and scripts). Claude Code can apply matching skills automatically, while explicitly invoked skills run when the user requests them.

## Skills

| Skill | Triggers on | What it does |
|---|---|---|
| [`cloudflare-worker/`](cloudflare-worker/) | Cloudflare Workers, D1, Durable Objects, KV, or Workers AI work | Applies the same sectioned runtime and schema guidance as Copilot's Cloudflare agent. |
| [`typescript-linting/`](typescript-linting/) | TypeScript/JSON linting, formatting, or configuration work | Applies the same import, typing, style, and tooling guidance as Copilot's linting agent. |
| [`decision-log/`](decision-log/) | Track decisions during implementation, including `/decision-log`; retrieve evidence for `/review-of-work` | Persists options, choices, rationale, change checkpoints, and evidence in a local ignored database using a bundled portable CLI. |
| [`humanize-writing/`](humanize-writing/) | Any substantive writing task (emails, posts, docs, PR descriptions, essays...) | Actively avoids generic "AI-sounding" tells -- overused vocabulary, boilerplate phrases, robotic sentence rhythm, formulaic structure. |
| [`review-of-work/`](review-of-work/) | Requests to review or debrief completed agent work, including `/review-of-work` | Teaches the diagnosis, alternatives, decision, implementation, and testing in a review of at most 20 minutes. |
| [`technical-writer/`](technical-writer/) | Technical documentation, procedures, API docs, and READMEs | Grounds technical claims in project sources and organizes instructions for the reader's task. |
| [`write-like-bob/`](write-like-bob/) | Requests for a blog post, dev.to article, or write-up meant to sound like Bob Fornal | Reproduces Bob's actual writing voice, built from reading all 121 of his published [dev.to](https://dev.to/rfornal) articles. |

Also included: [`write-like-bob.skill`](write-like-bob.skill) -- a packaged, portable copy of the
`write-like-bob` skill for installing elsewhere without cloning this repo.

## Subagents

| Agent | Triggers on | What it does |
|---|---|---|
| [`agents/socratic-tutor.md`](agents/socratic-tutor.md) | Requests to be quizzed or tutored Socratically on a document | Given a document plus the correct answers/derivations, runs a guided Socratic dialogue -- questions instead of lectures, real room for counter-argument, and a closing assessment of depth of understanding and session effectiveness. |
| [`agents/update-pr.md`](agents/update-pr.md) | Requests to update a PR branch from `main` or a specified source branch | Merges the source branch, resolves conflicts, tests changed code and fixes integration issues, and pushes the verified result to the PR. Include `main=develop` in the agent request to use `develop` instead of `main`. |

Subagents are a different Claude Code primitive from skills: subagents run in an isolated
context and are invoked deliberately (via the Agent/Task tool, or by name), with their own
restricted toolset and system prompt. Skills can be automatic or explicitly user-invoked.

## Installation

Claude Code loads skills from `~/.claude/skills/<skill-name>/` (personal, all projects) or
`.claude/skills/<skill-name>/` (a single project). To install one of these:

```bash
mkdir -p ~/.claude/skills
cp -r cloudflare-worker ~/.claude/skills/
cp -r typescript-linting ~/.claude/skills/
cp -r decision-log ~/.claude/skills/
cp -r humanize-writing ~/.claude/skills/
cp -r review-of-work ~/.claude/skills/
cp -r technical-writer ~/.claude/skills/
cp -r write-like-bob ~/.claude/skills/
```

Or drag the `.skill` file into Claude Code / claude.ai when prompted to save a skill.

Skills can apply automatically when a request matches their `description`.
For a debrief, run `/review-of-work` after the agent's task or ask to review
the work, optionally identifying a PR, diff, or commit. Install
`humanize-writing` alongside it for the debrief's final writing pass; the
review skill also includes a fallback if it is unavailable.
Install `decision-log` alongside `review-of-work` and run `/decision-log`
**before implementation** to capture choices while they are made. The debrief
reads the matching existing log and can clear that session afterward when
explicitly requested; it cannot recover unreported decisions afterward.
For consistent capture, add an instruction
to the target harness's project/user instructions to load `decision-log` at
the start of implementation tasks and retain its database path and session
ID through context changes. Installing the skill alone does not guarantee
it will be invoked on every task.
`technical-writer` also uses `humanize-writing` for its prose pass when
available and includes its own fallback.

Claude Code loads subagents from `~/.claude/agents/<name>.md` (personal, all projects) or
`.claude/agents/<name>.md` (a single project). To install:

```bash
cp agents/socratic-tutor.md ~/.claude/agents/
cp agents/update-pr.md ~/.claude/agents/
```

For the optional test-discovery helper used by `update-pr`, see the [installation and usage instructions](../README.md#update-pr).

---

## Shared Harness Assets

`cloudflare-worker` and `typescript-linting` are native Claude skills adapted
from Copilot's sectioned agents. Their full references live inside each
skill directory, so copying the directory is enough.

`persistent-memory.md` contains the same portable guidance as Copilot's file.
It is not loaded automatically: apply relevant entries through your supported
project/user instructions, such as `CLAUDE.md`, rather than assuming the
filename registers a memory store.

`tools/find_related_tests.py` is the same optional PR helper used by both
harnesses. From this folder, install it with:

```bash
mkdir -p ~/.local/share/agent-bob
cp tools/find_related_tests.py ~/.local/share/agent-bob/
```

The decision-log and prose checkers remain bundled inside their skills.
See the [cross-harness guide](../README.md#cross-harness-assets) for source
ownership and synchronization. Don't edit generated copies independently.

## `decision-log`

I want the options and rationale recorded while the work is happening.
The [Decision Log guide](decision-log/README.md) covers the full workflow:
install, capture, review, then clear one session or reset the selected log.

Local engineering decision capture, independent of the agent's context
window. Records actual alternatives, choices, rationale, and follow-up
implementation/check checkpoints with evidence references. Defaults in the
skill workflow to a project-local `.agent-bob/decisions.sqlite3`, after
verifying it is ignored. Supports retrospective labels, append-only
corrections, read-only retrieval for debriefs, and confirmed per-session
clearing once the evidence has served its purpose. Other sessions are
preserved; cleanup is never automatic.
The standalone skill also offers `reset --confirm` to clear all sessions in
one selected database. Whole-database reset is not part of `/review-of-work`.

**Contents:**
- `README.md` -- user guide, runnable CLI examples, field reference, and troubleshooting.
- `SKILL.md` -- setup, capture checkpoints, failure handling, and read-only retrieval.
- `scripts/decision_log.py` -- standalone Python 3 CLI; no third-party dependencies.
- `evals/evals.json` -- capture, recovery, missing history, and failure scenarios.

The entire skill directory is portable; no sibling repository tooling is
required after installation. Other harnesses can follow the same workflow
and run the bundled script directly. See the [CLI usage](../README.md#local-decision-log)
for standalone installation.

## `technical-writer`

A source-grounded workflow for drafting, revising, and reviewing technical
documentation. It covers task structure, verified examples, scope boundaries,
and a final accuracy and clarity check. Pair it with `humanize-writing` for
the prose pass; it works independently when that skill is unavailable.

**Contents:**
- `SKILL.md` -- technical writing workflow and completion evidence.
- `evals/evals.json` -- scenarios for a procedure, missing API detail, and a bounded edit.

## `review-of-work`

An evidence-grounded teaching handoff for a completed feature, task, or bug.
It explains all five aspects of the work, separates documented history from
inference, and includes an optional recall or transfer question with an answer.
It applies `humanize-writing` to the final draft. It is a walkthrough, not an
automatic code review. It uses `decision-log` in read-only evidence mode when
available, preserving contemporaneous/retrospective/unknown timing and
checking recorded implementation claims against the actual diff. It may
clear the reviewed session afterward on explicit request, without removing
other sessions.

**Contents:**
- `SKILL.md` -- debrief workflow, writing pass, and 20-minute presentation budget.
- `references/learning-research.md` -- research rationale, sources, and access limitations.
- `evals/evals.json` -- prompts for documented work, missing history, ambiguous scope, and an interactive review.

## `humanize-writing`

Every commonly-cited "sign of AI writing" -- Wikipedia's own [[igns of AI writing](https://en.wikipedia.org/wiki/Wikipedia:Signs_of_AI_writing) guideline, journalism on the topic (Rolling Stone, Reuters Institute, NPR, Washington Post), NLP/stylometric research, and detection-tool writeups -- converges on the same short list of tells: a cluster of overused vocabulary (`delve`, `tapestry`, `robust`, `leverage`...), boilerplate phrases ("it's important to note," "in today's fast-paced world"), suspiciously uniform sentence rhythm, and a handful of formulaic structural moves (rule-of-three lists, a canned "challenges and future outlook" section). None of these individually proves anything -- the research is unanimous that no single word or habit is a reliable tell on its own, and reflexively stripping something like every em dash can itself read as stilted. What actually reads as generic is leaning on the whole cluster of defaults at once instead of making real choices.

**Contents:**
- `SKILL.md` -- the checklist-driven workflow: write normally first, then pass the draft against a   vocabulary/phrase/rhythm/structure/specificity checklist before delivering.
- `references/signs-of-ai-writing.md` -- the exhaustive word/phrase/pattern list, the em-dash caveat   (that specific "tell" is the most viral and the most overstated -- see the sourcing inside), and full citations.
- `scripts/check_ai_tells.py` -- an objective scanner for banned vocabulary/phrase hits, em-dash rate, and a sentence-length "burstiness ratio" (stdev / average -- low means suspiciously uniform rhythm). Run it against a draft for a second opinion:
  ```bash
  python scripts/check_ai_tells.py path/to/draft.txt
  ```
- `evals/evals.json` -- test prompts and objective assertions used to validate the skill.

## `write-like-bob`

A voice profile built by reading all 121 articles at [dev.to/rfornal](https://dev.to/rfornal) (2019-2026, ~95,000 words), analyzed in five independent chronological passes and cross-checked for patterns that held steady across all seven years -- not just a couple of articles. The result is a distinctive, well-evidenced voice: short declarative sentences, an ellipsis used as a mid-sentence pause rather than just a trail-off, sentence-openers like "So,"/"Then,"/"Basically,"/"Now,", a Problem &rarr; Attempt &rarr; Failure &rarr; Resolution arc, bold-italic (`***word***`) for emphasis, a closing Summary/Conclusion that echoes the opening almost verbatim, and a self-deprecating, first-person voice that frames technical facts as personal experience.

**Contents:**
- `SKILL.md` -- the operational guide: how to open, how to build sentences, how to structure a piece, how to handle emphasis and voice, plus a worked before/after example.
- `references/voice-notes.md` -- the full evidence behind every rule in `SKILL.md`, organized the same way (sentence habits, structure, recurring phrases, tone, punctuation), with direct quotes and source article filenames for each pattern.
