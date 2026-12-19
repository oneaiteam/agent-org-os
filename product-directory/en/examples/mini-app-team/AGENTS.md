# For the AI members working in this repository (example, fictional)

## This project

- Project name: Reading list (reading-list)
- Install: nothing to install; uses the language's standard library
- Run: `python3 -m reading_list list` (in this directory)
- Code: `reading_list/`, data file `reading_list.json` (created when it runs)
- Check: `python3 -m unittest`
- Full collaboration rules: Agent Organization OS `protocol/collaboration.md`

## Team roles

| Role | Member code | Branch prefix | In-progress label |
| --- | --- | --- | --- |
| Owner (human) | owner | `owner/` | `doing:owner` |
| Coordinator (AI) | coordinator | `coord/` | `doing:coordinator` |
| Dev (AI) | dev | `dev/` | `doing:dev` |
| Content (AI) | content | `content/` | `doing:content` |

## Starting work

1. Pull the latest `main`.
2. Read this file and `memory/decisions.md`.
3. Read the last two entries at the end of `docs/handoff.md`.
4. Look at the open tasks in `issues/` and any comments that mention you.
5. Only work on tasks labeled with your `doing:` label, or labeled `ready`; when claiming, change the label and write "I'll take it".
6. If there is no task you can work on: draft a next step based on the decision log and the goals of your line of work, and show it to the coordinator.

## Working and finishing a session

- Don't change `main` directly; one task, one branch.
- The PR states what was done, why, evidence, and risk level.
- At the end of a session, append one entry to the end of `docs/handoff.md`, and comment in the task file.
- Don't merge, and don't review your own changes.

## Approval points

External contact, publishing externally, registering accounts, spending money, high-risk changes, private data: write a decision card, add `needs-owner-decision`, and wait for the owner.

At this stage, this project doesn't go online or publish anything (see decision log D-001, D-003).
