# copilot

This folder contains native Copilot custom agents, portable skills, and
local tooling. The same capabilities are available in `claude/`; see the
[cross-harness guide](../README.md#cross-harness-assets).

## Files

- `persistent-memory.md`: durable preferences and implementation defaults that should remain stable across tasks.
- `cloudflare_worker.agent.md`: parent instructions for Cloudflare Worker and D1 work; links to sectioned guidance in `sections/cloudflare/`.
- `typescript_linting.agent.md`: parent instructions for TypeScript linting and style enforcement; links to sectioned guidance in `sections/ts-lint/`.
- `update-pr.agent.md`: PR update agent; links to the merge, verification, and push workflow in `sections/pr-update/`. Defaults to `main`; include `main=develop` in the agent request to use `develop` instead.
- `socratic-tutor.agent.md`: read/search-only Socratic tutor, adapted from the Claude subagent without Claude-specific model/tool settings.
- `skills/`: `decision-log`, `humanize-writing`, `review-of-work`,
  `technical-writer`, `write-like-bob`, `cloudflare-worker`, and
  `typescript-linting`. Each is a complete `SKILL.md` package with its
  applicable references, scripts, and evaluation fixtures.
- `tools/find_related_tests.py`: portable PR test-discovery helper.
- `sections/`: modular instruction content referenced by agent files.

## Purpose

Use `persistent-memory.md` to capture high-value defaults that improve consistency, such as:

- architecture preferences
- framework defaults
- platform constraints
- recurring implementation rules

Keep entries short and specific so they are easy to apply and maintain.

Use the `*.agent.md` files to define task-focused operating instructions that can be split into reusable section files under `sections/`.

To install the PR update agent in another repository, copy `update-pr.agent.md` to its `.github/agents/` directory and copy `sections/pr-update/` to `.github/agents/sections/pr-update/` so the workflow link remains valid.
For its optional test-discovery helper, see the [installation and usage instructions](../README.md#update-pr).

## Install In A Target Repository

From this repository's root, replace `/path/to/project` with your target:

```bash
mkdir -p /path/to/project/.github/agents /path/to/project/.github/skills
cp copilot/*.agent.md /path/to/project/.github/agents/
cp -r copilot/sections /path/to/project/.github/agents/
cp -r copilot/skills/. /path/to/project/.github/skills/
mkdir -p ~/.local/share/agent-bob
cp copilot/tools/find_related_tests.py ~/.local/share/agent-bob/
```

Copy complete skill directories, not just their `SKILL.md` files. Their
relative links and bundled scripts remain valid after installation. Skill
discovery and slash-command support depend on the Copilot client; explicitly
request a skill by name when automatic discovery isn't available. Installing
assets does not guarantee they run for every task.

For decision capture, load `decision-log` before implementation. Use
`/path/to/project/.github/skills/decision-log/scripts/decision_log.py` as the
script path and the same ignored project-local database across harnesses.
`review-of-work` reads the matching session and can clear it on request.
Whole-database `reset --confirm` belongs only to `decision-log`.
The [Decision Log guide](skills/decision-log/README.md) explains the lifecycle;
its Claude installation example is replaced by the Copilot steps above.

`persistent-memory.md` is portable guidance, not an automatically registered
memory store. Apply the relevant entries through your client's supported
project/user instructions; don't assume copying the file activates them.

## Update Guidelines

- Add only durable preferences, not one-off task notes.
- Prefer one bullet per rule.
- Avoid duplicates and merge overlapping statements.
- Remove outdated rules promptly.
- Keep wording implementation-focused (what to do, not long rationale).
- Keep `*.agent.md` files as index documents that reference section files rather than embedding long rule sets inline.
- Update linked section documents when behavior/rules change, and keep parent agent file section lists in sync.
- Edit canonical assets described in the [cross-harness guide](../README.md#cross-harness-assets),
  then run `python3 tools/sync_harness_assets.py` from the repository root.
  Generated skill/tool copies should not be edited independently.

## Current Memory Snapshot

The current memory emphasizes:

- Worker Script API preference over Cloudflare APIs
- Angular defaults (SoC, LTS, Angular Material)
- backend-first approach when appropriate
- explicit `rootDir` requirements in Angular TS6+ when `outDir` is set
- hash-tag URLs for Angular on Cloudflare
