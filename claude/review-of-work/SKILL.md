---
name: review-of-work
description: >
  Post-task debrief after an agent completes a feature, task, or bug fix.
  Trigger when the user asks to review work, explain what changed, walk through
  a fix, or debrief an agent run. Explains diagnosis, options, decision
  rationale, implementation, and verification in 20 minutes or less.
---

# Review of Work

Deliver a structured engineering debrief that helps the user build a reusable
mental model of the change, not just hear what files changed. This is a
learning-focused handoff, not an automatic code review or a request to change
code. Default to a self-contained written review; use an interactive
walkthrough only when requested. Include reading, cited-code inspection, and
the recall check in the time estimate. Never exceed **20 minutes**, or the
user's shorter stated limit.

## Writing pass

After drafting the debrief, invoke the `humanize-writing` skill and apply its
checklist before delivering it. If that skill is not installed or available,
say so briefly and apply this fallback: replace generic vocabulary and
boilerplate with plain, specific language; vary sentence rhythm naturally;
avoid formulaic transitions and repetitive list patterns; and use emphasis
and punctuation deliberately rather than mechanically.

The writing pass must not remove the required debrief sections, evidence
labels, precise technical terms, or time limit. Do not invent details to make
the prose sound personal. Treat any checker as a prompt for judgment, not a
pass/fail gate.

## Time budget

Scale the scope to the actual change, not a file-count rule applied blindly:

| Scope | Total time | Approximate review length |
| --- | ---: | ---: |
| Small, localized fix | 5-8 min | 500-800 words |
| Medium feature or bug | 10-14 min | 900-1,300 words |
| Large, cross-cutting change | 15-20 min | 1,400-1,800 words |

These are planning ranges, not guarantees of reading speed. Count diagrams,
code excerpts, and the recall check in the budget. Prefer leaving out
boilerplate and deferring detail to the PR over crowding out the user's time
to inspect cited symbols and think. If the user sets a shorter limit, scale
down. An unusually complex change does not justify exceeding the cap.

## Establish the evidence

1. Identify the specific task from the conversation, agent handoff, PR,
   commit, or diff. If more than one task fits, ask which one. For a task from
   another session, request enough artifacts to identify it if needed.
2. Inspect the relevant diff, changed files, symbols, and available test
   output. Choose a comparison base that includes the task's relevant
   committed, staged, unstaged, and untracked changes; don't attribute
   unrelated work to the agent. Inspect enough surrounding code to explain
   the changed boundary. Do not modify the repository.
3. Keep observed facts separate from inferences. Code shows what changed, not
   necessarily what the agent considered, why they chose it, or what they ran.
   Never invent symptoms, eliminated suspects, alternatives, rationale,
   failures, test results, or coverage. State when the history or proof is
   unavailable.
4. Do not run tests to manufacture a historical account. If fresh validation
   is useful and appropriate, label it as run now and report its actual
   outcome. Distinguish tests added from tests run.

## Required sequence

Adapt technical depth to the user's familiarity. If unknown, use plain
language, define necessary terms, and give paths and symbols for inspection.
Use these six sections in order:

### 1. 60-second mental model

Open with:
- **Thesis:** one sentence on what changed and which behavior or invariant
  should now hold.
- **Scope:** touched files, public surface if any, and total estimated
  minutes.
- **Boundary map:** a compact ASCII or Mermaid diagram of the one boundary
  where data or control changed (`before -> after`). Use prose instead if no
  diagram clarifies the change; do not make a sprawling diagram.

### 2. Diagnosis: symptom -> mechanism

Explain the causal chain: trigger or requirement gap, evidence, and the
mechanism that explains the behavior. Include one to three eliminated
suspects only when actual investigation or evidence rules them out. Explain
why the issue escaped earlier checks only when evidence supports it. If
diagnosis history is missing, distinguish a current-code inference from the
agent's documented investigation; say when the evidence cannot establish a
root cause.

### 3. Options considered

Compare actual options recorded in the agent history or design artifacts,
using only decision-relevant drivers such as correctness, blast radius,
migration cost, performance, or reversibility:

| Option | Mechanism | Upside | Downside | Risk or disqualifier |
| --- | --- | --- | --- | --- |

Include doing nothing or a minimal patch when relevant. Never invent three
neat options to make the decision look rigorous. If the record contains no
alternatives, say that. A code-grounded retrospective possibility may be
included only when useful, labeled clearly as **not recorded as considered**;
do not portray a strawman as a serious alternative.

### 4. Decision and rationale

State the choice in brief ADR style:
- **Choice:** selected approach.
- **Decisive driver:** one or two constraints supported by the record.
- **Accepted trade-off:** what remains worse, imperfect, or intentionally
  unsupported.
- **Revisit trigger:** a concrete future condition that would justify
  reconsidering the choice.

If motivation, trade-off, or a revisit trigger was not recorded, say so or
label any recommendation as retrospective; do not pass it off as history.

### 5. Implementation: subgoal walkthrough

Group changes into **two to five subgoals**, not an alphabetical or
file-by-file inventory. For each, name the intent (for example, "Validate
input at the boundary"), cite the relevant `path` and symbol, and explain the
invariant each change preserves. Trace one representative input or failure
through the new behavior. Call out non-obvious coupling, ordering constraints,
and failure modes only when relevant. Show only a minimal excerpt or seam
that carries the invariant; never paste full files or large diffs.

### 6. Verification and blind spots

Map each important behavior or risk to the check and result:

| Behavior or risk | Check actually performed | Observed result |
| --- | --- | --- |

Mark unrun checks as **not run**, and failures, skips, or unknowns accurately.
Do not treat a test's presence as proof it passed. End with:
- **What this proves:** the behavior the observed checks pin down.
- **What it does not prove:** material gaps such as concurrency, scale,
  schema drift, mocks hiding real I/O, or skipped suites. Include only gaps
  relevant to this change.

### 7. Three-minute retention check

Close with two or three brief, short-answer prompts, not multiple choice:

1. **Invariant:** What would break if a specific guard, mapping, or ordering
   constraint were removed?
2. **Transfer:** Where else could the same failure mode occur?
3. **Failure condition:** What input or operational change would invalidate
   today's choice?

Use only questions relevant to the change; don't manufacture a third prompt
for a simple fix. Put concise, specific reference answers immediately below
in a collapsed `<details><summary>Reference answers</summary>...</details>`
block so the reader can try recalling first. In an interactive review, ask
one question at a time, give specific and supportive correction, and offer
the answer or stop if the user prefers. Never require participation to get
the review.

## Avoid

- Chronological tool narration; keep the symptom-to-mechanism causal links.
- Diff paraphrase, oversized code blocks, or detail that displaces the
  user's time to inspect and reason.
- Post-hoc rationalization, fake options, or claiming a suspect was ruled out
  without evidence.
- Treating green unit tests, especially mocked tests, as proof of overall
  system behavior. Make material blind spots explicit.
- Exceeding the total time budget. Reading speed, code-inspection depth, and
  recall time all count.

For research rationale, evidence limits, and design trade-offs, see
`references/learning-research.md`.
