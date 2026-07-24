# Design: coverage-first, adaptive-depth grilling

## Failure mode

A one-question-at-a-time interview without traversal state can become an
unbounded depth-first search:

```text
Q1 -> Q1.F1 -> Q1.F2 -> Q1.F3 -> ...
```

Each answer makes the next follow-up locally reasonable, while the original
coverage map disappears. A fixed follow-up count is safer, but it creates a
second failure mode: asking unnecessary questions merely to consume a quota.

Grill Me Plus treats depth as a user-controlled ceiling and lets an explicit
clarity gate decide whether the next follow-up has enough information value.

## State model

| State | Purpose | Stable fields |
|---|---|---|
| Main queue | Preserve planned coverage | ID, dimension, dependency, status |
| Follow-up queue | Resolve answer-driven uncertainty | source ID, used count, cap, risk, blocking |
| Cap policy | Bound each branch | session cap, per-branch overrides |
| Decision ledger | Preserve user decisions | question ID, answer, assumption, confidence |
| Parking lot | Keep unresolved branches visible | source ID, reason, revisit condition |

The queues are logical conversation state. The skill requires no database or
external runtime.

## Cap resolution

Resolve the active cap in this order:

```text
per-branch user override
    > session-wide user setting
    > model-selected initial cap from 1-5
```

Recommend `3` for an ordinary session when the user gives no setting. Always
announce the selected value. Allow `0` to disable follow-ups.

The cap applies to the total number of follow-ups owned by one main question,
including any revisits. It is a ceiling, not a target.

## Clarity gate

After every answer, ask whether another follow-up could materially change the
decision or downstream reasoning.

Continue only when at least one condition holds:

1. Two plausible interpretations lead to different recommendations.
2. The user has not made the decision or supplied a testable rule.
3. An unstated assumption blocks a downstream main question.
4. A high-impact risk is neither mitigated nor explicitly accepted.

Stop immediately when the decision is sufficiently clear, the remaining
ambiguity is immaterial, the user accepts the risk, another main question has
higher information value, or the cap is reached.

## Scheduling policy

```text
build 5-9 main questions
resolve and announce follow_up_cap

while an unanswered main question exists:
    ask the next main question
    evaluate the answer with the clarity gate

    while material ambiguity remains:
        if branch follow-ups used == active cap:
            park the risk and provisional assumption
            break
        if advancing breadth has higher information value:
            queue the branch
            break
        ask the next labeled follow-up
        evaluate the new answer with the clarity gate

    return to the next main question

after the first coverage pass:
    revisit queued branches by risk while budget remains
```

## Question identity

A **main question** covers an independent decision dimension. It receives a
stable ID such as `Q3`.

A **follow-up** exists because an earlier answer left a material ambiguity. It
is numbered sequentially under the owning main question: `Q3.F1`, `Q3.F2`.
Its label displays used count and active cap, such as `2/5`.

A newly discovered independent dimension becomes an **added main question**. It
must not be hidden inside a follow-up branch.

## Observable invariants

1. Every question is labeled as main, follow-up, or added main.
2. Every follow-up points to a stable main-question source.
3. The active session cap and any branch override are visible.
4. The number of follow-ups for a branch never exceeds its active cap.
5. A clear answer stops the branch before the cap is exhausted.
6. The agent asks one question per turn.
7. Every non-superseded main question receives a first pass before closure.
8. Parked branches and provisional assumptions appear in the final summary.
9. The agent never implements merely because the interview is complete.

These invariants form the behavioral contract used by the evaluation cases.
