# Grill Me

`grill-me` is an agent skill for pressure-testing plans without getting trapped
in a single line of follow-up questions.

It keeps the useful parts of a relentless, one-question-at-a-time interview and
adds an explicit traversal protocol:

- planned questions stay on a visible main line (`Q1`, `Q2`, ...);
- answer-driven questions identify their source (`Q2.F1`);
- no branch gets more than two consecutive follow-ups by default;
- new independent concerns become added main questions instead of hidden branches;
- coverage checkpoints show what has and has not been challenged;
- the agent does not implement anything until the user explicitly authorizes it.

## Why

Pure depth-first interviewing is easy to derail. A detailed answer creates
another question, which creates another, and the original risk map disappears.
Pure breadth-first interviewing has the opposite problem: it touches every topic
but may never resolve a dangerous ambiguity.

Grill Me uses bounded depth within a breadth-first coverage loop. See
[the design note](docs/design.md) for the state model and scheduling rules.

## Install

With the Skills CLI:

```sh
npx skills add yuexiongHNU/grill-me --skill grill-me -g
```

Or copy `skills/grill-me` into the skills directory used by your agent.

Invoke it explicitly:

```text
$grill-me Pressure-test this launch plan. Do not implement it yet.
```

The skill also supports natural-language triggers such as “grill this design”
when the host allows implicit skill invocation.

## Example protocol

```text
[Main Q2/7 · Scope]
Why it matters: an undefined boundary makes success impossible to measure.
Which user group is explicitly out of scope for the first release?
Recommended answer: exclude internal-admin workflows; validate the core buyer
journey first, at the cost of a temporary manual back office.

[Follow-up Q2.F1 · from Q2 · depth 1/2]
...

Coverage: 3/7 main questions · 1 follow-up resolved · 1 branch parked
```

Labels are translated to the user's language, while IDs remain stable.

## Validate

```sh
python tests/test_skill_contract.py
python scripts/build_release.py --output dist
python tests/test_release_archive.py
```

The repository also includes model-agnostic behavioral cases in
[`evals/cases.json`](evals/cases.json). They describe the expected invariants
for forward tests in any compatible agent harness.

Release steps are documented in [`docs/releasing.md`](docs/releasing.md).

## Status and compatibility

The skill is currently experimental (`0.x`). Its Markdown instructions follow
the common Agent Skills folder convention and include Codex UI metadata.
Behavior still depends on the host agent honoring skill instructions.

There is no package publication, telemetry, network service, or runtime
dependency in this repository.

## Origin and license

This project was inspired by the concise `grill-me` / `grilling` workflow in
[`mattpocock/skills`](https://github.com/mattpocock/skills). It is a substantial
rewrite focused on branch scheduling and coverage visibility. The upstream
copyright notice is retained in [LICENSE](LICENSE) and [NOTICE](NOTICE).

Licensed under the MIT License.
