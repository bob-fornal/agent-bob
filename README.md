# agent-bob

Personal workspace for skills, agents, and local tools used with Claude Code
and GitHub Copilot.

This repository currently contains:

- `claude/`: skill packages, subagent definitions, and references for Claude Code.
- `copilot/`: native agents, portable skill packages, shared tools, and persistent guidance.

## Repository Layout

```text
claude/
  README.md
  write-like-bob.skill
  agents/
    socratic-tutor.md
    update-pr.md
  cloudflare-worker/
    SKILL.md
    references/
  typescript-linting/
    SKILL.md
    references/
  persistent-memory.md
  tools/
    find_related_tests.py
  decision-log/
    SKILL.md
    scripts/
      decision_log.py
    evals/
      evals.json
  humanize-writing/
    SKILL.md
    evals/
      evals.json
    references/
      signs-of-ai-writing.md
    scripts/
      check_ai_tells.py
  review-of-work/
    SKILL.md
    evals/
      evals.json
    references/
      learning-research.md
  technical-writer/
    SKILL.md
    evals/
      evals.json
  write-like-bob/
    SKILL.md
    references/
      voice-notes.md
copilot/
  cloudflare_worker.agent.md
  typescript_linting.agent.md
  socratic-tutor.agent.md
  update-pr.agent.md
  sections/
    cloudflare/
    ts-lint/
    pr-update/
  skills/
    decision-log/
    humanize-writing/
    review-of-work/
    technical-writer/
    write-like-bob/
    cloudflare-worker/
    typescript-linting/
  tools/
    find_related_tests.py
  persistent-memory.md
tools/
  decision_log.py
  find_related_tests.py
  sync_harness_assets.py
```

## Cross-Harness Assets

Both folders provide the same capabilities, using native formats. Claude
uses skills and subagents; Copilot uses portable skills and custom agents.
The scripts don't depend on either harness.

| Capability | Claude | Copilot |
| --- | --- | --- |
| Decision capture and debrief | `decision-log/`, `review-of-work/` | Same complete packages under `skills/` |
| Prose and technical writing | `humanize-writing/`, `technical-writer/`, `write-like-bob/` | Same complete packages under `skills/` |
| Cloudflare and TypeScript linting | `cloudflare-worker/`, `typescript-linting/` | Native agents plus equivalent packages under `skills/` |
| Socratic tutoring | `agents/socratic-tutor.md` | `socratic-tutor.agent.md` with Copilot tool names |
| PR updates | `agents/update-pr.md` | `update-pr.agent.md` and `sections/pr-update/` |
| Persistent guidance | `persistent-memory.md` | `persistent-memory.md` |
| PR test discovery | `tools/find_related_tests.py` | `tools/find_related_tests.py` |

Install from [Claude's guide](claude/README.md#installation) or
[Copilot's guide](copilot/README.md#install-in-a-target-repository). Copy whole
skill directories so references, evaluation fixtures, and scripts travel
together. Persistent guidance must be applied through supported instructions;
neither memory file is automatically activated.

Keep one source for each behavior:

- Claude owns the writing, decision-log, and review skill packages and the
  Socratic tutor definition.
- Copilot owns `sections/cloudflare/`, `sections/ts-lint/`,
  `sections/pr-update/`, their parent agents, and `persistent-memory.md`.
- `tools/find_related_tests.py` owns the shared PR helper.

`tools/sync_harness_assets.py` materializes those sources in both folders,
adapting native frontmatter and reference paths where needed. It also keeps
the Claude PR workflow aligned with Copilot's workflow. Edit the source, not
the generated copies, then run:

```bash
python3 tools/sync_harness_assets.py
python3 tools/sync_harness_assets.py --check
```

`--check` reports missing or differing generated files without writing them.
Synchronization doesn't install assets into another project or activate a
skill. Runtime permissions, discovery, and command naming still depend on
the harness.

## Local Decision Log

I want a review to explain the choice, not just the resulting diff. The
[Decision Log guide](claude/decision-log/README.md) walks through installation,
project-local storage, capture, review, and cleanup. Start there for a complete
task workflow; the commands below are the standalone CLI reference.

The [`decision-log` skill](claude/decision-log/SKILL.md) captures decisions
during implementation and supplies evidence for `/review-of-work`. Enable
it before work begins, not only at debrief time. Its bundled CLI records
decisions outside the agent session using Python 3's standard library. Any
harness that can run local commands can use the same database; no service
or network connection is required. Install the standalone CLI outside this
checkout if you want to use it from other projects:

```bash
mkdir -p ~/.local/share/agent-bob
cp claude/decision-log/scripts/decision_log.py ~/.local/share/agent-bob/
```

`tools/decision_log.py` remains a compatibility entry point within this
checkout; copy the bundled script above for a standalone installation.

Start a log for each agent session, retaining the returned `id`:

```bash
python3 ~/.local/share/agent-bob/decision_log.py start <<'JSON'
{"label": "Project task"}
JSON
```

Record a decision using that ID. Include every option actually considered,
the chosen option exactly as listed, and the known rationale:

```bash
python3 ~/.local/share/agent-bob/decision_log.py add --session SESSION_ID <<'JSON'
{"title": "Storage", "options": ["SQLite", "JSON files"], "choice": "SQLite", "reasoning": "SQLite supports concurrent writes.", "changes": ["Planned: local decision store"], "evidence": ["Requirement: concurrent capture"], "timing": "contemporaneous"}
JSON
```

List sessions with `python3 ~/.local/share/agent-bob/decision_log.py sessions`
and retrieve one with `python3 ~/.local/share/agent-bob/decision_log.py show
--session SESSION_ID`. All output is JSON. The database is
`$XDG_STATE_HOME/agent-bob/decisions.sqlite3`, or
`~/.local/state/agent-bob/decisions.sqlite3` if `XDG_STATE_HOME` is unset.
The database is created with owner-only permissions; back it up or delete it
locally as needed. Records may contain sensitive project context: don't record
secrets or commit the database, and use appropriate local access controls.

For a project-local database, add `/.agent-bob/` to the project's root
`.gitignore` before recording anything (this repository already ignores it).
From the project root, specify the same path before every command:

```bash
python3 ~/.local/share/agent-bob/decision_log.py --db .agent-bob/decisions.sqlite3 start <<'JSON'
{"label": "Project task"}
JSON
python3 ~/.local/share/agent-bob/decision_log.py --db .agent-bob/decisions.sqlite3 sessions
```

Use the same `--db` option with `add` and `show` too. Relative paths resolve
from the current working directory; use an absolute path if commands may run
from different directories. The tool creates the directory and database, but
does not modify or verify ignore rules. Check with
`git check-ignore -v .agent-bob/decisions.sqlite3` before recording. Git ignore
rules do not protect files that are already tracked, and they are not access
controls. Choosing another path does not move existing records.

Optional `changes` and `evidence` arrays link decisions to planned/actual
paths, symbols, requirements, and observed checks. Append implementation
checkpoints and corrections referencing the original decision ID rather than
overwriting history. `timing` is `contemporaneous` (default) or `retrospective`;
legacy records are shown as `unknown`. A timestamp is the insertion time,
not proof that a decision was recorded when made. `sessions` and `show` open
existing databases read-only; they fail rather than create a missing log.
Older databases migrate only on a write.

Sessions are disposable review evidence. After consuming one in
`/review-of-work`, explicitly request cleanup or run:

```bash
python3 ~/.local/share/agent-bob/decision_log.py --db .agent-bob/decisions.sqlite3 clear --session SESSION_ID --confirm
```

This deletes that session and all its entries atomically, not other sessions.
`--confirm` is required. The database remains for future tasks; clearing does
not securely erase SQLite pages, backups, or copies. Reviews never clear logs
automatically. Use `sessions` to verify removal.

For a complete logical clean of **all sessions in one database**, use the
standalone `decision-log` skill's reset workflow, not `/review-of-work`:

```bash
python3 ~/.local/share/agent-bob/decision_log.py --db .agent-bob/decisions.sqlite3 reset --confirm
```

This requires confirmation, preserves the empty database for reuse, and does
not securely erase old SQLite pages or copies. Other database files are not
affected. Verify `sessions` returns `[]` afterward.

To enable capture in a harness, add the following to its project or user
instructions, adjusting the path if installed elsewhere:

> At the start of a task, run `python3 ~/.local/share/agent-bob/decision_log.py
> start` with a JSON object containing a `label` on stdin. Retain the returned
> session ID through context changes. Whenever a meaningful decision is made,
> run `python3 ~/.local/share/agent-bob/decision_log.py add --session <id>`
> with a JSON object on stdin containing `title`, `options` (an array of
> distinct strings), `choice` (one of those strings), and `reasoning`.
> Add `changes` and `evidence` arrays for scoped implementation checkpoints
> and observed checks; mark later reconstructions with
> `"timing": "retrospective"` and name their sources.
> Record the options and rationale actually known; don't invent missing
> alternatives or private reasoning. Don't record secrets. Report logging
> errors rather than claiming the decision was saved.

For project-local storage, also instruct the agent to pass
`--db <project-root>/.agent-bob/decisions.sqlite3` before each command and
confirm that directory is ignored before recording.

This is cooperative capture, not transcript monitoring: it only records
what the agent explicitly submits. It cannot guarantee every decision or
unreported alternative is captured. Harnesses must support local command
execution and permit the instruction and storage path; hosted or sandboxed
sessions may not have access to the same local filesystem.

## Claude Skills

### `humanize-writing`

Use for substantive prose where the output should read naturally and avoid common AI-writing tells.

- Main guide: `claude/humanize-writing/SKILL.md`
- Deep reference: `claude/humanize-writing/references/signs-of-ai-writing.md`
- Optional checker: `python claude/humanize-writing/scripts/check_ai_tells.py <path-to-draft>`

### `technical-writer`

Use for source-grounded technical documentation, procedures, API docs, and
READMEs. It pairs task-focused documentation with the `humanize-writing`
prose pass when available.

- Main guide: `claude/technical-writer/SKILL.md`
- Evaluation scenarios: `claude/technical-writer/evals/evals.json`

### `write-like-bob`

Use when drafting content in Bob Fornal's established writing voice (for example dev.to posts and technical write-ups).

- Main guide: `claude/write-like-bob/SKILL.md`
- Voice evidence notes: `claude/write-like-bob/references/voice-notes.md`
- Portable package: `claude/write-like-bob.skill`

### `review-of-work`

Ask for `/review-of-work` or a review after an agent completes a task to get a
learning-focused walkthrough of its diagnosis, options, decision,
implementation, and testing in 20 minutes or less. It uses `humanize-writing`
for a final prose pass, with a fallback if that skill is unavailable.
It reads available `decision-log` records and explicitly distinguishes
recorded history from retrospective inference. It can clear the reviewed
session afterward when explicitly requested; otherwise it is read-only.

- Main guide: `claude/review-of-work/SKILL.md`
- Research and limitations: `claude/review-of-work/references/learning-research.md`

### `decision-log`

Use `/decision-log` before implementation to capture actual options, choices,
rationale, and follow-up change/check checkpoints in a local ignored database.
Provides per-session create, read, and confirmed clearing for short-lived
review evidence.
Install alongside `review-of-work` for evidence-grounded debriefs; the log
remains usable from other harnesses through its bundled CLI.

- Main guide and capture/retrieval workflow: `claude/decision-log/SKILL.md`
- Standalone CLI: `claude/decision-log/scripts/decision_log.py`
- Evaluation scenarios: `claude/decision-log/evals/evals.json`

For additional details on installation and usage, see `claude/README.md`.

## Claude Subagents

Unlike automatically applied skills, subagents are invoked by name via Claude Code's Agent tool or Task delegation.

### `socratic-tutor`

Given a document and the correct answers/derivations, runs a Socratic dialogue that leads the student to the answer through questions rather than direct instruction, allows genuine counter-argument, and closes with a written assessment of understanding depth and session effectiveness.

- Definition: `claude/agents/socratic-tutor.md`

Install by copying into `~/.claude/agents/` (all projects) or `.claude/agents/` (a single project):

```bash
cp claude/agents/socratic-tutor.md ~/.claude/agents/
```

### `update-pr`

Merges `main` into a PR branch, resolves conflicts, tests changed code and fixes integration issues, then commits and pushes the result. Include `main=develop` in the agent request to use `develop` instead, or set `main=<branch>` to another source branch.

- Claude definition: `claude/agents/update-pr.md`
- Copilot definition: `copilot/update-pr.agent.md` (with its linked `sections/pr-update/` workflow)

The optional test-discovery helper uses Python 3 and Git. Install it where both agents can find it:

```bash
mkdir -p ~/.local/share/agent-bob
cp tools/find_related_tests.py ~/.local/share/agent-bob/
```

Record the PR head commit before the merge, then run the helper from the target repository after resolving and staging conflicts:

```bash
python3 ~/.local/share/agent-bob/find_related_tests.py --base <fetched-pr-base-ref> --before-merge <pre-merge-pr-head-commit>
```

It reports changed files, changed tests, and filename-based test candidates as JSON. It includes staged, unstaged, and untracked files; unrelated changes must be handled before the merge. Filename matches cannot identify all affected tests, especially indirect dependencies or shared configuration, so use the project's test-selection tools or coverage data and run a broader suite when needed. The helper does not run tests.

## Copilot Memory

The `copilot/persistent-memory.md` file stores durable guidance that can be reused across sessions.

Current themes include:

- Cloudflare preference (Worker Script API over Cloudflare APIs)
- Angular defaults (separation of concerns, LTS, Angular Material)
- Backend-first implementation preference when appropriate
- Angular TS6+ `rootDir` requirements when `outDir` is set
- Hash-tag URL notation for Angular apps hosted on Cloudflare

See `copilot/README.md` for maintenance guidelines.

## Maintenance

- Keep `SKILL.md` files focused on trigger conditions and operating rules.
- Put evidence, examples, and long explanations under each skill's `references/` folder.
- Keep `copilot/persistent-memory.md` concise, factual, and stable.
- Update this root README when folders are added, removed, or renamed.
