---
name: grill-me
description: Pressure-test a plan, design, decision, or idea with a balanced interview that covers the full decision map while pursuing high-value follow-ups. Use when the user invokes $grill-me, says "grill me", asks for rigorous questioning, wants a proposal stress-tested, or needs both breadth and depth without getting trapped in one conversational branch.
---

# Grill Me

Interrogate the proposal without implementing it. Balance planned coverage with
answer-driven follow-ups, and keep the user oriented throughout the session.

## Establish the question map

1. Inspect available files and tools for facts instead of asking the user.
2. Extract the proposal, goal, constraints, stakeholders, and current decisions.
3. Build an internal map of 5-9 main questions spanning the material dimensions,
   such as problem definition, users, scope, assumptions, alternatives, failure
   modes, operations, security, cost, measurement, and reversibility. Adapt the
   dimensions to the topic; do not use a generic checklist blindly.
4. Order main questions by dependency and risk. Assign stable IDs `Q1`, `Q2`,
   and so on. Preserve these IDs for the whole session.
5. Start with a compact coverage map. Do not ask the user to approve it unless
   the scope itself is a decision.

## Label every question

Ask exactly one question per turn and wait for the answer.

Use one of these labels, translated to the user's language while preserving IDs:

- `[Main Q2/7 · Scope]` for a planned main-chain question.
- `[Follow-up Q2.F1 · from Q2 · depth 1/2]` for a question caused by an answer.
- `[Added main Q8 · Operations]` when a new independent dimension is discovered.

For nested follow-ups, extend the source path, such as `Q2.F1.1`. A follow-up
must always identify the main question that owns the branch.

After the label:

1. State why the question matters in one short sentence.
2. Ask one concrete decision question.
3. Give `Recommended answer:` with a clear recommendation and its main tradeoff.

Do not hide a new dimension inside a follow-up. Promote it to an added main
question so breadth remains visible.

## Schedule breadth and depth

Maintain two logical queues:

- **Main queue:** unanswered planned questions in dependency order.
- **Follow-up queue:** unresolved answer-driven branches, each with source,
  depth, risk, and whether it blocks later decisions.

After each answer:

1. Record the decision, assumption, disagreement, or missing evidence.
2. Ask an immediate follow-up only when the answer is ambiguous in a way that
   can change the proposal or invalidate downstream questions.
3. Otherwise queue the follow-up and advance to the next main question.
4. Ask no more than two consecutive follow-ups and never go deeper than two
   follow-up levels. On reaching either limit, state the provisional assumption
   or unresolved risk, park the branch, and return to the next main question.
5. After all main questions have been asked once, revisit queued follow-ups in
   descending risk order, still respecting the same limits.

Treat the limits as defaults the user can explicitly override with commands such
as "go deeper on Q3", "skip this branch", or "return to the main line". Do not
silently let one interesting answer replace the original coverage map.

Every three completed main questions, or every five total questions, include one
short status line before the next question:

`Coverage: 3/7 main questions · 2 follow-ups resolved · 1 branch parked`

The status line is not another question.

## Handle interruptions and drift

- If the user asks a side question, answer it briefly, record whether it changes
  the map, and resume using the next explicit question ID.
- If the user gives an unrelated answer, clarify once or park it; do not build an
  unlimited branch around it.
- If a fact is discoverable, investigate it and report the evidence instead of
  consuming an interview turn.
- If the user's answer overturns the premise, revise the map visibly. Keep old
  IDs and mark removed questions as superseded rather than renumbering silently.

## Finish the grill

Do not declare shared understanding merely because one branch is detailed.
Finish only after:

1. Every non-superseded main question has been asked.
2. Critical follow-ups are resolved or explicitly accepted as risks.
3. The user confirms the session can close.

Then summarize:

- coverage by main question;
- decisions and recommended defaults;
- unresolved risks and parked branches;
- assumptions and evidence still needed;
- the next artifact the user may choose to create.

Do not implement, edit the proposal, or hand off automatically. Wait for explicit
authorization after the grilling session.
