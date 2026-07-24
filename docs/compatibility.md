# Cross-agent compatibility

Last reviewed: 2026-07-24.

Grill Me Plus keeps its portable behavior in
[`skills/grill-me-plus/SKILL.md`](../skills/grill-me-plus/SKILL.md). That file
uses the shared Agent Skills shape: a `SKILL.md` entry point, `name` and
`description` frontmatter, and Markdown instructions. The optional
`agents/openai.yaml` file supplies Codex UI metadata; it is not part of the
portable behavior contract.

## Support levels

- **Contract-tested:** repository tests validate the portable schema, behavioral
  markers, localized documentation, and release archive.
- **Format-compatible:** the host documents support for `SKILL.md` skills and
  the package matches its basic discovery format.
- **Runtime validation pending:** the project has not yet completed a host-level
  smoke test covering discovery, explicit invocation, adaptive early stopping,
  follow-up caps, and return to the main-question queue.

Format compatibility is not a promise that every model will follow every
instruction perfectly.

## Current matrix

| Host | Install or import | Explicit invocation | Current status |
|---|---|---|---|
| Codex | `npx skills add yuexiongHNU/grill-me-plus --skill grill-me-plus -g --agent codex -y` | `$grill-me-plus` | Contract-tested; host behavior remains model-dependent |
| Claude Code | `npx skills add yuexiongHNU/grill-me-plus --skill grill-me-plus -g --agent claude-code -y` | `/grill-me-plus` | Format-compatible; runtime validation pending |
| Cursor | `npx skills add yuexiongHNU/grill-me-plus --skill grill-me-plus -g --agent cursor -y` | `/grill-me-plus` | Format-compatible; runtime validation pending |
| WorkBuddy | Import the built ZIP, or copy the skill folder to `~/.workbuddy/skills/grill-me-plus/` | `@skill:grill-me-plus` | Package-format compatible; import and runtime validation pending |
| Hermes Agent | `npx skills add yuexiongHNU/grill-me-plus --skill grill-me-plus -g --agent hermes-agent --copy -y` | `/grill-me-plus` | Format-compatible; runtime validation pending |

Here, **Claude** means Claude Code. Installing a filesystem skill does not make
it automatically available in the Claude web or desktop application.

The generic installation command in the README lets the Skills CLI detect the
current agent. Use an explicit `--agent` value when installing for a different
host or when several agents are installed on the same machine.

## WorkBuddy package

Build the local ZIP before importing it:

```sh
python scripts/build_release.py --output dist
```

Then upload `dist/grill-me-plus-0.2.0.zip` from WorkBuddy's local Skill import
surface. The archive contains `grill-me-plus/SKILL.md` and the optional Codex
metadata. WorkBuddy's `agent_created` field is intentionally absent: it controls
host-managed self-updating and is not required by Grill Me Plus's portable
instruction contract.

## What must pass before a host becomes runtime-tested

1. The host discovers `grill-me-plus` from its documented skill directory.
2. Its native explicit invocation syntax loads the correct skill.
3. The agent asks exactly one labeled question per turn.
4. A clear answer stops follow-ups before the configured ceiling.
5. A reached ceiling parks the risk and returns to the main queue.
6. The session finishes only after breadth coverage and user confirmation.

The model-agnostic scenarios in [`evals/cases.json`](../evals/cases.json) define
the expected behavior for those checks.

## Upstream references

- [Agent Skills specification](https://agentskills.io/specification)
- [Claude Code skills](https://code.claude.com/docs/en/slash-commands)
- [Cursor Agent Skills announcement](https://cursor.com/changelog/2-4)
- [WorkBuddy Skill documentation](https://www.workbuddy.cn/docs/workbuddy/From-Beginner-to-Expert-Guide/Function-Description/Skills-Market)
- [Hermes Agent Skills System](https://github.com/NousResearch/hermes-agent/blob/main/website/docs/user-guide/features/skills.md)
- [Skills CLI supported agents](https://github.com/vercel-labs/skills#supported-agents)
