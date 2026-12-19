# Label list

The names are required; use a plain ASCII colon `:`. Colors are suggestions. English version of `templates/labels.md`; the Chinese version uses Chinese label names (for example `待认领` for `ready`). Pick one language for a project and use it consistently.

| Label | Suggested color | Description |
| --- | --- | --- |
| `ready` | `C5DEF5` | Can be picked up. Once picked up, change it to your own `doing:` label |
| `doing:coordinator` | `6F42C1` | The coordinator is working on it |
| `doing:dev` | `1D76DB` | Dev is working on it |
| `doing:content` | `FBCA04` | Content is working on it |
| `doing:owner` | `0E8A16` | The owner is working on it |
| `needs-owner-decision` | `D93F0B` | Waiting for the owner to decide; can exist together with `doing:` |
| `blocked` | `B60205` | Blocked; keep the original `doing:` |
| `task` | `0052CC` | Work to be done |
| `idea` | `BFDADC` | Recorded only, not executed |
| `risk:low` | `C2E0C6` | Docs, copy |
| `risk:medium` | `FEF2C0` | Ordinary features |
| `risk:high` | `F9D0C4` | Core logic, security, money, permissions |

Add or remove `doing:` labels to match your team, one per member, and update the role table in `AGENTS.md` to match.

An Issue can have only one `doing:` label at a time. `ready` and any `doing:` label are never kept together.

## Creating labels with the GitHub CLI

Run this in the project repository directory. Labels that already exist with the same name are skipped.

```bash
gh label create "ready" --color C5DEF5 --description "Can be picked up"
gh label create "doing:coordinator" --color 6F42C1 --description "The coordinator is working on it"
gh label create "doing:dev" --color 1D76DB --description "Dev is working on it"
gh label create "doing:content" --color FBCA04 --description "Content is working on it"
gh label create "doing:owner" --color 0E8A16 --description "The owner is working on it"
gh label create "needs-owner-decision" --color D93F0B --description "Waiting for the owner to decide"
gh label create "blocked" --color B60205 --description "Blocked; don't reassign for now"
gh label create "task" --color 0052CC --description "Work to be done"
gh label create "idea" --color BFDADC --description "Recorded only, not executed"
gh label create "risk:low" --color C2E0C6 --description "Docs, copy"
gh label create "risk:medium" --color FEF2C0 --description "Ordinary features"
gh label create "risk:high" --color F9D0C4 --description "Core logic, security, money, permissions"
```

Without GitHub, write the labels on the "Labels:" line at the top of `issues/NNN-task-name.md`.
