# Decision Log

I want the review to explain what changed, which options were considered,
and why one was chosen. Waiting until the end of an agent session leaves
too much of that history missing.

So, record the decision when it happens. Keep it local. Read it during
`/review-of-work`, then clear it when it has served its purpose.

This guide covers setup and day-to-day use. The [skill instructions](SKILL.md)
define the agent's capture, review, and cleanup rules.

## The Problem

A diff shows the resulting code. It doesn't show every option the agent
considered, a constraint that ruled one out, or a choice that was later
reversed. An end-of-task explanation can fill those gaps with a plausible
story ... but that doesn't make it the recorded history.

`decision-log` saves explicit decision summaries and implementation
checkpoints in SQLite. The file lives outside the agent's context, usually
in the project's ignored `.agent-bob/` directory. No server. No network.

It still depends on the agent submitting the records. ***Unreported
decisions stay unknown.*** This isn't a transcript watcher or a way to
extract private reasoning.

## Install The Skill

You need Python 3, Git for project-local ignore checks, and a harness that
can run local commands. The CLI uses only Python's standard library.

From this repository's root, install the two skills for Claude Code:

```bash
mkdir -p ~/.claude/skills
cp -r claude/decision-log ~/.claude/skills/
cp -r claude/review-of-work ~/.claude/skills/
```

Install `humanize-writing` too if you want the review's normal writing pass:

```bash
cp -r claude/humanize-writing ~/.claude/skills/
```

Then, start a task with a request like this:

```text
/decision-log Track decisions while implementing this task. Use the
project-local ignored database. Retain the database path and session ID
for /review-of-work.
```

Installing the skill doesn't guarantee capture on every task. Invoke it
before implementation, or add an instruction to the harness's project/user
instructions to load it at the start of implementation tasks.

For another harness, use [SKILL.md](SKILL.md) as the workflow and run the
bundled script directly. Slash-command names are harness-specific; the CLI
isn't. Hosted sessions also need access to the same local filesystem.

## Keep The Database Out Of Git

In the target project's root `.gitignore`, add this line once:

```gitignore
/.agent-bob/
```

This repository already has it. Before recording, run these commands from
the target project root:

```bash
git check-ignore -v .agent-bob/decisions.sqlite3
git ls-files -- .agent-bob
```

The first command should show the matching ignore rule. The second should
print nothing. If files are already tracked, stop and resolve that with the
project owner; adding an ignore rule won't untrack them.

Now, set the paths for the manual examples below. Stay in the same shell:

```bash
LOG="$HOME/.claude/skills/decision-log/scripts/decision_log.py"
DB="$PWD/.agent-bob/decisions.sqlite3"
```

Use an absolute database path so a later directory change doesn't start
writing to a different log. The tool creates the file and missing directories,
but it doesn't configure or verify Git ignore rules.

The database file is created with owner-only permissions. Don't record
secrets, credentials, or raw transcripts. Ignoring a folder prevents normal
Git inclusion; it doesn't make the data encrypted or protect local backups.

## Create A Session

Create one session for the task:

```bash
python3 "$LOG" --db "$DB" start <<'JSON'
{"label": "Task: input validation; base: replace-with-starting-commit; pre-existing changes: none"}
JSON
```

Replace the example label with the real task, starting commit if available,
and any pre-existing worktree changes. `git rev-parse HEAD` and
`git status --short` provide that starting context.

The command returns a JSON object containing `id`, `label`, and `created_at`.
Copy its actual `id` into this variable:

```bash
SESSION_ID='replace-with-returned-session-id'
```

Retain that ID and the database path through handoffs and context resets.
Don't start another session just because the agent forgot the first ID.
Use `sessions` to find it; confirm the task if more than one could match.

## Record The Choice, Then The Change

Record a meaningful choice before applying it when possible:

```bash
python3 "$LOG" --db "$DB" add --session "$SESSION_ID" <<'JSON'
{
  "title": "Invalid input handling",
  "options": ["Reject invalid input", "Return a default result"],
  "choice": "Reject invalid input",
  "reasoning": "A default result would hide invalid input. The requirement is to return an explicit error.",
  "changes": ["Planned: validate input at the parser boundary"],
  "evidence": ["Requirement: invalid input must produce an explicit error"],
  "timing": "contemporaneous"
}
JSON
```

This is sample data. Use the options and rationale actually known for your
task, not this example's story. The command returns the decision ID.

After implementation, append a checkpoint. Reference that decision ID in
the title, keep its choice, and describe the actual paths/symbols changed.
Add observed check commands and outcomes to `evidence`. If a check wasn't
run, say so. A planned change isn't proof that code changed.

| Field | What To Record |
| --- | --- |
| `title` | A short decision or checkpoint name. |
| `options` | Distinct, non-empty strings for every option actually considered. One is allowed if no alternatives were recorded. |
| `choice` | An exact match for one of the option strings. |
| `reasoning` | The stated constraints and rationale; known trade-offs or revisit conditions when available. |
| `changes` | Optional array of planned or actual change descriptions with paths/symbols. |
| `evidence` | Optional array of source references and observed checks. |
| `timing` | `contemporaneous` by default; `retrospective` for a later reconstruction. |

The first four fields are required. Later reconstructions should name their
source and uncertainty. Older records can read as `unknown` timing. The
timestamp is when the record was inserted, not proof of when a decision
was made.

Changed your mind? Append the new decision and reference the earlier ID.
Correct an error the same way. Don't overwrite the history.

## Read It During The Review

List the available sessions, then read the matching one:

```bash
python3 "$LOG" --db "$DB" sessions
python3 "$LOG" --db "$DB" show --session "$SESSION_ID"
```

Both commands return JSON and open an existing database read-only. They
don't create or migrate a missing log.

Give the agent the absolute database path and actual session ID:

```text
/review-of-work Review this task using the decision-log database at
<absolute-database-path>, session <actual-session-id>. Check the records
against the task's diff and available test output.
```

The review cites recorded choices, separates later reconstruction from
contemporaneous capture, and checks change claims against the diff. Missing
records stay missing. Logged test claims aren't independent proof that the
tests passed.

## Clear One Session

Once the review has used the evidence, ask `/review-of-work` to clear that
specific session after preparing the debrief. Or run it yourself:

```bash
python3 "$LOG" --db "$DB" clear --session "$SESSION_ID" --confirm
python3 "$LOG" --db "$DB" sessions
```

`clear` removes that session and all its entries atomically. Other sessions
stay in place. Check the returned `cleared` value and decision count, then
verify the session is absent from the list.

Cleanup is never automatic. Keep the log if you want another review.

## Reset The Whole Log

For a complete logical clean, use `/decision-log` directly and specify that
***all sessions*** in the selected database should be reset. This operation
isn't part of `/review-of-work`.

```bash
python3 "$LOG" --db "$DB" reset --confirm
python3 "$LOG" --db "$DB" sessions
```

`reset` removes every session and entry in that database, including unrelated
tasks stored there. Check the returned counts and verify the list is `[]`.
The empty database remains usable. Other database files aren't affected.

Both cleanup commands require `--confirm` and an existing database. They
perform logical deletion, not secure erasure of SQLite pages, backups,
exports, or copies of the debrief.

## When Something Fails

Errors go to stderr with a `decision_log:` prefix and a nonzero exit status.
Missing command arguments are reported by the argument parser. Don't treat
either as a successful write.

| Problem | What To Do |
| --- | --- |
| `session not found` | Check the database path and list sessions. The session may already have been cleared. |
| Missing database during read or cleanup | Confirm the path. Don't create a replacement to disguise missing history. |
| Database permission error | Inspect its local access permissions and get approval before changing them. Don't silently switch databases. |
| Invalid JSON or choice mismatch | Correct the input. The choice must match a listed option exactly. |
| Interrupted write | Read the session before retrying; it may already contain the entry. |
| Lost context | Recover the path and ID from the handoff, or confirm the matching session from `sessions`. |

Without `--db`, the CLI uses
`$XDG_STATE_HOME/agent-bob/decisions.sqlite3`, falling back to
`~/.local/state/agent-bob/decisions.sqlite3`. An explicit `--db` keeps the
project-local examples consistent. Selecting another path doesn't move
existing records.

## Summary

Record the decision when it happens. Keep it local. Read it during
`/review-of-work`, then clear it when it has served its purpose.

The useful part is the evidence captured along the way ... not a more
convincing explanation invented afterward.
