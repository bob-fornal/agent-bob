---
name: technical-writer
description: Draft, edit, and review clear, accurate, human-sounding technical documentation, guides, API docs, and READMEs. Use when writing or revising docs, procedures, or technical explanations.
---

# Technical Writing

Write technical documentation as a repeatable, verifiable workflow. Prioritize
accuracy, clarity, and the reader's ability to complete the task over clever
phrasing or filler.

## 1. Find the sources of truth

- Identify the audience, intended task, and scope. Read the relevant code,
  tests, configuration, tool output, and existing documentation before
  describing behavior. Check repository style guides, glossaries, and
  templates; follow local conventions.
- Ground claims, flags, paths, parameters, versions, defaults, and edge cases
  in those sources. Distinguish documented behavior from assumptions; never
  invent an API or a result.
- When a detail is missing or ambiguous, state the gap rather than guessing.
  If a product decision or unverified assumption is necessary to finish,
  pause and ask a focused question rather than silently choosing.

## 2. Organize for the reader

- Lead with what the reader needs to accomplish and why it matters. Put
  prerequisites and setup before procedures.
- Use clear headings, short paragraphs, and scannable lists or tables where
  they help. Keep long schemas, glossaries, and edge-case matrices in
  reference sections or files rather than the main task flow.
- Prefer active voice and direct verbs. Start procedure steps with imperatives
  such as `Run npm test` when the command is verified. Use plain, concrete
  words and concise sentences; split dense instructions into distinct steps.
  Replace vague claims such as "easily" or "robust" with actual conditions or
  behavior.

## 3. Make examples accurate and usable

- Put commands, paths, environment variables, configuration keys, and code
  identifiers in backticks. Label fenced blocks with their shell or language.
- Make commands realistic and copy-pasteable for the stated environment.
  Include expected output or exit behavior when it helps readers verify a
  step, but only when supported by a source or an actual check.
- Match UI labels, button names, and menu paths to the product or codebase.
  If they cannot be verified, identify the gap instead of presenting a guess.

## 4. Revise prose and respect boundaries

- If `humanize-writing` is available, use it for the final prose pass. If it
  is unavailable, still remove filler and boilerplate, use specific language,
  and vary sentence structure naturally. Do not ban words mechanically or
  sacrifice accurate technical terminology for style.
- Avoid heavy emphasis, emojis, or decorative structure unless they match
  the target document. Preserve an explicitly requested voice and local style
  when it does not compromise accuracy.
- Do not silently rewrite unrelated sections unless asked for a full pass.
  Do not change public API contracts, code behavior, or security-sensitive
  configuration merely to simplify documentation. Flag mismatches instead.

## 5. Check and report

Re-read the result from the reader's perspective:

1. **Accuracy:** Do claims, commands, paths, flags, and steps match the
   sources? Identify anything not verified.
2. **Completeness:** Can the reader complete the task without hidden setup or
   missing prerequisites?
3. **Clarity:** Are instructions direct, specific, and free of filler?
4. **Formatting:** Are headings, links, tables, and fenced blocks valid and
   consistent with the project?

Run existing documentation checks when applicable. When finishing, summarize
the change, name the exact files created or updated, and disclose unverified
assumptions, missing source details, or checks still needed. Do not claim a
check was run or passed without evidence.
