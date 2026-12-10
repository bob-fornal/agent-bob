---
name: review-of-work
description: Use only when the user explicitly asks for a review or walkthrough of work an agent has done on a feature, task, or bug, such as "review the work you just did" or "/review-of-work". Teach the diagnosis, options, decision, implementation, and testing in 20 minutes or less. This is a learning-oriented handoff, not an automatic code review or a request to change code.
disable-model-invocation: true
---

# Review of Work

Explain the work so the user can understand and maintain it, not just learn
what files changed. Deliver a self-contained written walkthrough by default;
do not make the user answer questions before receiving it. An explicit request
for an interactive walkthrough is also fine. The complete review, including
any exercises and answers, must fit in **20 minutes or less**, or the user's
shorter stated limit.

## Establish the evidence

1. Identify the work the user means from the conversation. If multiple tasks
   are plausible, ask which one. Use the original request, available agent
   conversation or handoff, changed files, diff, tests, and recorded command
   results as available. Inspect enough surrounding code to explain the flow.
   For work from another session, ask for a PR, commits, diff, or handoff if
   the scope cannot otherwise be identified.
2. Select the comparison base carefully: include relevant committed, staged,
   unstaged, and untracked work as appropriate, without attributing unrelated
   changes to the task. Do not assume the whole worktree or latest commit is
   the task. Read repository material without modifying it.
3. Distinguish what the record shows from a current-code inference. A diff
   shows what changed, not necessarily what the agent thought, tried, or ran.
   Never invent a diagnosis process, considered alternatives, rationale, test
   result, failure, or coverage. If an important fact is unavailable, say so
   in the relevant section rather than leaving it out.
4. Do not run tests just to manufacture a historical account. If fresh
   validation is useful and appropriate, clearly label it as performed now,
   with its actual result. Never present unrun tests as passing.

## Teach the work

Adapt technical depth to the user's stated familiarity; if unknown, use plain
language, define necessary terms, and provide paths for deeper inspection.
Lead with the problem, outcome, and one key takeaway. Then cover all five
questions, even when evidence is incomplete:

1. **Diagnosis:** What was observed, what evidence narrowed the cause, and
   what cause was established? Separate a documented investigation from a
   reconstruction based on current evidence.
2. **Options:** Compare the actual alternatives in the record and their most
   relevant tradeoffs. If none are recorded, say so; offer a plausible
   alternative only if it can be grounded in the code and label it as a
   retrospective possibility, not something the agent considered. For a
   straightforward task, do not manufacture a comparison.
3. **Decision:** State what was chosen and the recorded reason. If the reason
   is missing, say so; any inferred benefit or tradeoff must be labeled as
   inference, not the agent's historical motivation.
4. **Implementation:** Trace one representative input or failure through
   the old and new behavior, showing the important change and why it works.
   Point to the most useful file paths and symbols or line ranges. Use a
   small excerpt or text diagram only when it clarifies the mechanism.
5. **Testing:** Report actual commands or checks and their observed outcomes
   if available. Explain which behavior and edge cases they exercise and
   what remains untested. Distinguish tests added from tests actually run,
   and passing tests from skipped, failed, or unknown results.

Use concrete evidence links or paths next to consequential claims, not a
file-by-file inventory. Avoid pasting large diffs, boilerplate, or speculative
details. If evidence is thin, keep the same structure and explicitly state
the gaps; ask for missing artifacts only when needed to identify the work.

## Make it stick

- Organize around one causal story and a representative example. Contrast the
  key alternatives only on decision-relevant criteria.
- End with one or two short, optional recall or transfer questions tied to the
  actual change, followed by concise answers so the written review stands
  alone. For interactive reviews, ask one question at a time, offer specific,
  supportive correction, and stop questioning if the user prefers an answer.
- Give a realistic total time estimate at the start. Budget for reading,
  following the example, and the optional questions; keep the written review
  compact (normally at most 1,200 words, shorter for small changes). These
  are planning heuristics, not a guarantee of reading speed. In interactive
  mode, allocate time among the five topics and checks, compress or stop the
  checks as needed, and never require follow-up participation.
- Optionally suggest revisiting a recall question later; do not imply that
  spaced practice has already happened or schedule a reminder.

For the research rationale, source access limits, and design tradeoffs, see
`references/learning-research.md`.
