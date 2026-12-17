# Learning research behind the review

## Contents

- [Scope and evidence quality](#scope-and-evidence-quality)
- [Findings and design implications](#findings-and-design-implications)
  - [Why this presentation structure](#why-this-presentation-structure)
  - [Retrieval and spacing](#retrieval-and-spacing)
  - [Self-explanation and examples](#self-explanation-and-examples)
  - [Feedback and prior knowledge](#feedback-and-prior-knowledge)
- [Attention, ordering, and comprehension in code review](#attention-ordering-and-comprehension-in-code-review)
- [Skill structure and measurement](#skill-structure-and-measurement)
- [Limits and choices](#limits-and-choices)

## Scope and evidence quality

The design combines research on learning with practical constraints of an
agent-to-developer handoff. These studies are not trials of this skill, its
20-minute budget, or agent-generated technical explanations. The proposed
format is a reasoned application, not a proven improvement in retention.
Learner expertise, task complexity, available time, and willingness to
participate affect which supports are useful.

Research for this skill on 2026-12-10 was limited by external DNS failures.
The primary papers and abstracts below could not be opened directly. Two
independently authored public GitHub summaries were accessible: an
[abstract-level Dunlosky source note](https://github.com/jangtrinh/design-os-pedagogy/blob/4b9cd2e80a3c85654a9feca28b81dc6e812c9647/60-evidence/sources/evidence-dunlosky-2013-learning-techniques.md)
and a
[feedback and learning research catalogue](https://github.com/WillieTheWhale/heelcode/blob/96ee2767cd21ded6fd40b201872a5401188e3c05/docs/research/education-policy-review/sources/feedback-learning.json).
They report their own primary-source checks; those checks are not independent
verification in this session. Treat the mapping below as provisional and
revisit the original studies when available.

A second research pass on 2026-12-12 reached primary sources on code-review
attention and comprehension and on skill structure; see the two sections
after the learning-science findings. That pass did not re-open the
learning-science papers above (Dunlosky, Chi, Bisra, Renkl, Hattie,
Kluger, Kalyuga), so their status is unchanged.

## Findings and design implications

### Why this presentation structure

The following links from learning research to the skill's format are
**design rationales**, not direct evaluations of this debrief or guarantees
that a particular reader will retain more:

| Technique | Research connection | Application in this skill |
| --- | --- | --- |
| Replace search narration with causal links | Cognitive-load accounts distinguish task-relevant demands from avoidable demands on working memory. | Skip the agent's tool chronology; connect symptom, evidence, and mechanism so attention stays on the problem model. |
| Group implementation by subgoal | Worked examples and self-explanation research motivate organizing steps around meaningful principles rather than surface details. | Explain two to five intent-labeled subgoals and the invariant each preserves, not a list of edited files. |
| Orient with one boundary map | A compact visual alongside prose is a presentation heuristic; this research review did not establish a general dual-coding benefit for code debriefs. | Show one small control/data boundary before the detail, only when it reduces cross-file hunting. |
| Compare trade-offs and name a revisit trigger | ADR-style decision records are an engineering practice, not a learning-science intervention. | Preserve actual decision forces and accepted costs so later readers can reconsider the choice rather than cargo-cult it. |
| Ask short-answer recall questions | Practice testing and distributed practice received high utility ratings in the Dunlosky review; self-explanation was rated moderate. | Add a few constructed-recall and transfer prompts, then provide hidden reference answers for feedback. The prompts remain optional. |
| Set a hard time ceiling | A 20-minute limit is a product constraint, not a threshold derived from cognitive science. | Scale word count with task scope; omit boilerplate before cutting code-inspection and recall time. |

The idea that labels, diagrams, or a particular word budget will reliably
improve schema formation is a plausible design hypothesis, not a result
demonstrated by the sources listed here. In particular, "dual coding" should
not be used as a blanket justification for adding visuals: the boundary map
is included only when it makes a real relationship easier to see.

### Retrieval and spacing

Dunlosky et al., *Improving Students' Learning With Effective Learning
Techniques* (2013), reviewed ten techniques. The accessible source note says
the authors rated practice testing and distributed practice highly, and
self-explanation moderately, for general utility. Those are review judgments,
not promised effect sizes for this handoff.
[DOI](https://doi.org/10.1177/1529100612453266) |
[PubMed](https://pubmed.ncbi.nlm.nih.gov/26173288/)

**Application:** Offer one or two specific recall or transfer questions after
the explanation, with answers available. A later revisit is optional: one
session alone cannot create spaced practice. Do not confuse an immediate
correct answer with durable learning.

### Self-explanation and examples

The catalogue describes Chi et al., *Eliciting Self-Explanations Improves
Understanding* (1994), as a small study of eighth-grade learners using
circulatory-system text; prompted learners gained more than a rereading
comparison group. [DOI](https://doi.org/10.1207/s15516709cog1803_3)

It also describes Bisra et al., *Inducing Self-Explanation: a Meta-Analysis*
(2018), as a synthesis across varied study and problem-solving contexts.
[DOI](https://doi.org/10.1007/s10648-018-9434-x)

The same catalogue describes Renkl and Atkinson, *Structuring the Transition
From Example Study to Problem Solving* (2003), as a theoretical review
supporting worked examples and a gradual transition to independent work.
[DOI](https://doi.org/10.1207/S15326985EP3801_3)

**Application:** Walk one concrete input through the change, then invite the
reader to explain why it works or predict a nearby case. Make this optional
and short; neither a lengthy exercise nor an invented example of what
actually happened is necessary. A code walkthrough is an adaptation of worked
examples, not the same intervention as the studies.

### Feedback and prior knowledge

The catalogue describes Hattie and Timperley, *The Power of Feedback* (2007),
as a synthesis in which feedback can address goals, progress, and next steps.
[DOI](https://doi.org/10.3102/003465430298487)

It describes Kluger and DeNisi's 1996 feedback meta-analysis as finding that
feedback effects vary, including negative effects, and Kalyuga et al.'s
*The Expertise Reversal Effect* (2003) as a review of how guidance can become
less helpful with increasing expertise.
[Feedback DOI](https://doi.org/10.1037/0033-2909.119.2.254) |
[Expertise DOI](https://doi.org/10.1207/S15326985EP3801_4)

**Application:** In an interactive review, correct the specific reasoning
instead of judging the person, and adapt detail to the user's familiarity.
For a written review, include concise answers so feedback does not depend on
another turn. Do not infer expertise from job title or demand participation.

## Attention, ordering, and comprehension in code review

These sources study humans reviewing diffs, not readers of an agent-written
debrief. Applying them here is an analogy. Each claim below was checked by
three independent verifiers on 2026-12-12; none was refuted.

| Finding | Source and strength | Application in this skill |
| --- | --- | --- |
| Reviewing LLM-generated multi-file changes is a trust-calibration problem: with no confidence signal, reviewers read every line. A per-file risk signal was the proposed fix. | Gullstrand Heander et al., 2026 preprint, JetBrains/Lund ([arXiv 2606.01969](https://arxiv.org/pdf/2606.01969)). Not peer-reviewed; N=17 discovery, N=43 survey; effort reduction was expected by participants, not measured. **Medium.** | **Attention map** in section 1, ranked by observable signals with a stated reason. |
| An overview, then per-file analysis, then snippet detail all rated above midpoint (3.50, 3.69, 3.91 of 5). Experienced reviewers chunk large changes because otherwise it will not fit in their head, and chunking can lose the big picture. | Same preprint; Wurzel Gonçalves et al., 2025 think-aloud study, 10 reviewers, 25 reviews ([arXiv 2503.21455](https://arxiv.org/html/2503.21455v1)). **Medium.** | Core read first, then **details on demand** in collapsed blocks; the overview stays visible. |
| Reviewers follow the order a tool presents files in; later files get fewer comments and, for one defect type, lower detection. A replication found the effect significant but weak. | Fregnan et al., FSE 2022, and Baum et al., as summarized in arXiv 2503.21455. **Medium.** | **Needs your attention** goes in section 1, not only in section 6; subgoals are ordered by attention rank. |
| A triage order (blockers, high priority, pending, advisory) differs from a severity order: what the reader must act on first leads. | CodeRabbit findings documentation ([docs](https://docs.coderabbit.ai/change-stack/findings)). One vendor's design, not a tested result. **Medium.** | Attention items are ordered by what the reader must verify or decide first. |
| The more files in a change, the lower the share of review comments authors find useful. | Bosu, Greiler and Bird, MSR 2015 ([Microsoft Research](https://www.microsoft.com/en-us/research/?p=168510)). Correlational. **Medium.** | Two to five subgoals; scale down rather than enumerate every file. |
| Understanding the change is the key aspect of review; knowledge transfer and team awareness are core outcomes. Education is one of four expectations of review at Google and is broadly valued. | Bacchelli and Bird, ICSE 2013 ([Microsoft Research](https://microsoft.com/en-us/research/?p=164195)); Sadowski et al., ICSE-SEIP 2018 ([Google Research](https://research.google/pubs/modern-code-review-a-case-study-at-google/)); Wurzel Gonçalves et al., 2025. **High.** | Keeps the skill's learning-first framing: mental model and causal story before inventory. |
| Prescribed guidance had no strong overall effect on review performance. Guided checklists helped on a simple task; a plain checklist helped on a complex one. | Gonçalves et al., EMSE 2022, pre-registered, ~70 mostly novice developers ([Springer](https://link.springer.com/10.1007/s10664-022-10123-8)). Exploratory. **Low.** | **Light path** for small fixes; do not expect structure alone to produce learning. |

## Skill structure and measurement

| Finding | Source and strength | Application in this skill |
| --- | --- | --- |
| Keep SKILL.md under 500 lines; move detail to `references/` one level deep, say when to load each file, and give reference files over 100 lines a table of contents. | Anthropic skill best practices ([docs](https://platform.claude.com/docs/en/agents-and-tools/agent-skills/best-practices)); [Anthropic engineering post](https://www.anthropic.com/engineering/equipping-agents-for-the-real-world-with-agent-skills); [Agent Skills spec](https://agentskills.io/llms-full.txt). **High.** | SKILL.md says when to load this file; this file has a contents list. |
| Provide an output template and a quality checklist before finalizing; match strictness to the need. | Same best-practices page; [Complete Guide to Building Skills](https://resources.anthropic.com/hubfs/The-Complete-Guide-to-Building-Skill-for-Claude.pdf?hsLang=en). One verifier noted strict templates are aimed at data formats. **Medium.** | **Before delivering** checklist; the section sequence stays a loose template. |
| Evals check that a skill does what is expected; benchmark mode tracks pass rate, elapsed time, and tokens across versions. Reader time is not measured. | [Improving skill-creator](https://claude.com/blog/improving-skill-creator-test-measure-and-refine-agent-skills). **High.** | Evals use fixed fixtures in `evals/files/` and stand-in assertions: length bands, core-read size, time breakdown, attention placement. |

No source measured how long any review format takes to read or whether it
improves comprehension. The 20-minute fit is tested only through those
stand-in assertions. Open questions: whether readers trust or ignore the
attention ranks, and whether a triage-first, chunked debrief beats the
previous format in a side-by-side comparison.

## Limits and choices

- The causal story, subgoal organization, boundary map, decision comparison,
  word bands, and time allocation are practical design choices, not
  experimentally validated thresholds for software debriefs. The largest
  review permits up to 1,800 words only when reading, code inspection, and
  recall still plausibly fit the 20-minute cap. Accessibility needs and
  interaction speed matter.
- A test of immediate recall is not a measurement of long-term retention or
  transfer. A later, unassisted check on a new case would provide better
  evidence, but remains optional and outside this session's time budget.
- Source summaries report heterogeneous populations, domains, and
  interventions. They do not prove that these exact prompts improve a
  developer's learning, that all feedback helps, or that more explanation is
  always better.
- A polished option table can reward post-hoc rationalization. Record only
  alternatives evidenced in the history; label useful alternatives
  reconstructed from code as retrospective, and do not invent eliminated
  suspects.
- Passing mocked unit tests can leave real I/O and integration risks
  untouched. Pair each claim with the check actually run and name material
  blind spots; a green test label alone is not proof of system behavior.
- A long debrief can consume the whole learning budget. For a 1,500-word
  review, reading alone may take roughly 6-8 minutes; cited-code inspection
  and recall still need time inside the same hard cap. Treat word counts as
  planning aids and cut scope rather than rushing the user.
