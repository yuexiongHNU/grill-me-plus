# Design: bounded-depth grilling

## Failure mode

The original one-question-at-a-time pattern has no traversal state. A user's
answer can always justify one more follow-up, so the interview behaves like an
unbounded depth-first search:

```text
Q1 -> Q1.F1 -> Q1.F1.1 -> Q1.F1.1.1 -> ...
```

This produces detail without coverage. Merely telling the agent to “consider
breadth too” is not enough because it provides no observable scheduling rule.

## State model

The improved protocol maintains two logical queues:

| State | Purpose | Stable fields |
|---|---|---|
| Main queue | Preserve planned coverage | ID, dimension, dependency, status |
| Follow-up queue | Resolve answer-driven uncertainty | source ID, depth, risk, blocking |
| Decision ledger | Preserve what the user actually decided | question ID, answer, assumption |
| Parking lot | Keep unresolved branches visible | source ID, reason, revisit condition |

The queues are logical conversation state. The skill does not require a database
or external runtime.

## Scheduling policy

```text
build 5-9 main questions
while an unanswered main question exists:
    ask the next main question
    if its answer creates a blocking ambiguity:
        ask at most two follow-ups, to depth at most two
    queue non-blocking follow-ups
    return to the next main question

after the first breadth pass:
    revisit queued branches from highest to lowest risk
```

The two hard defaults—maximum consecutive follow-ups and maximum follow-up
depth—make branch capture testable. The user can override them explicitly when
a particular branch deserves a deep dive.

## Classification rules

A question is a **follow-up** when it exists only because of an earlier answer.
Its ID retains the source path, for example `Q3.F2`.

A question is a **new main question** when it introduces an independent
decision dimension that would still matter even if the source answer changed.
It receives the next main ID and is announced visibly.

A follow-up is **blocking** only when proceeding would make later questions
misleading or meaningless. “Interesting” is not the same as blocking.

## Observable invariants

1. Every question is labeled as main, follow-up, or added main.
2. Every follow-up points to a stable main-question source.
3. The agent asks one question per turn.
4. No branch exceeds the default depth or consecutive-follow-up budget.
5. Every non-superseded main question receives a first pass before closure.
6. Parked branches and provisional assumptions appear in the final summary.
7. The agent never implements merely because the interview is complete.

These invariants are the behavioral contract used by the evaluation cases.
