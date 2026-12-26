# Collaboration rules (v0)

> These rules are distilled from the daily practice of a real "one person + a team of AI agents", with specific names, accounts, tool lists, and internal information removed and replaced with generic role names. English translation of [protocol/collaboration.md](../../protocol/collaboration.md); if the two differ, the Chinese original wins.

This page is the authoritative rulebook of the whole system. `AGENTS.md` in the project root is the short version that AIs read every time they start work; if the two conflict, this page wins.

Label names below are the English labels from [en/templates/labels.md](../templates/labels.md). The Chinese version uses Chinese label names (for example `待认领` for `ready`).

## 1. Roles

| Role | Who | Responsible for | Does not |
| --- | --- | --- | --- |
| **Owner** (human) | The only person on the team | Sets direction and priorities; approves high-risk changes, external actions, spending money, registering accounts, and publishing; gives the final review of finished work | Doesn't need to assign work to each AI one by one |
| **Coordinator** (AI) | The owner's single point of contact | Breaks down tasks, opens Issues, assigns work, tracks progress, reviews and does final checks; writes up anything the owner must decide as a decision card; records the owner's decisions in the decision log on the same day and shares them with all members | Doesn't approve on the owner's behalf what the owner should approve; doesn't review or merge changes it wrote itself |
| **Specialists** (AI) | One or more AIs, split by specialty, for example dev, content, research, review | Pick up tasks, do the work, open PRs, write handoffs; move their own line of work forward every day, up to "a finished result the owner can review directly" | Don't merge; don't take external actions; don't expand the scope on their own |

The smallest team is "owner + 1 AI": in that case the AI acts as both coordinator and specialist. A common setup is "owner + coordinator + 2–4 specialists".

Each member has a role card; for the format, see [templates/role-card.md](../templates/role-card.md).

There is only one chain of command: owner ↔ coordinator ↔ specialists. The owner assigns work and changes priorities only through the coordinator. Change requests the owner writes in a PR are a review, and the author makes the changes.

## 2. The four layers of the board

| Layer | Where it lives | What it answers |
| --- | --- | --- |
| Rules | `AGENTS.md` in the project root | How to work |
| Tasks | Issues (or Markdown files in the `issues/` directory) | What to do now |
| Review | PRs and PR comments | How this round of changes is reviewed |
| Handoffs | `docs/handoff.md` | Where things stood last time |

Plus two memory files:

- `memory/decisions.md`: what the owner has decided.
- `logs/YYYY-MM-DD.md`: what got done each day, and what is blocked.

Chat history is not part of the board. Progress not written on the board can't be seen by the next session and is treated as not having happened.

**Without GitHub**: use `issues/NNN-task-name.md` instead of Issues, a branch plus a `pr/NNN.md` description instead of PRs, and write labels on the "Labels:" line at the top of the file. All other rules stay the same.

## 3. Task lifecycle

```mermaid
flowchart LR
  a["ready"] --> b["doing:member"]
  b --> c["Submit PR + handoff"]
  c --> d["Review / final check"]
  d -->|sent back| b
  d -->|delegated to coordinator| e["Merge, Issue closed"]
  d -->|needs owner approval| f["needs-owner-decision"]
  f -->|approved| e
  f -->|not agreed| b
  b -.->|blocked| g["blocked (keep doing label)"]
  g -.-> b
```

| Stage | Who | What happens | Mark on the board |
| --- | --- | --- | --- |
| Create task | Coordinator | Opens an Issue with five things: goal, scope, deliverable, definition of done, risk level; states the assignee, reviewer, and due time | `ready` or `doing:member` |
| Claim | Specialist | Removes `ready`, adds their own `doing:` label, comments "I'll take it" | `doing:member` |
| Do the work | Specialist | Creates a branch from the latest `main`, does the work, tests it | Branch + commits |
| Deliver | Specialist | Pushes the branch, opens a PR (what was done, why, evidence, risk level), appends a handoff | PR open |
| Review | Coordinator or another member | Reviews and does the final check based on evidence; authors don't review their own PRs | PR comments |
| Wait for approval | Coordinator | If the owner must approve, adds `needs-owner-decision` and writes a clear decision card | `needs-owner-decision` |
| Merge | Coordinator or owner | Who merges depends on the risk level (see "Review and merge" in section 4) | Issue closes automatically after merge |
| Blocked | Current assignee | Adds `blocked`, states what is blocking and who is needed | `blocked` + original `doing:` |

### Claiming rules

- Only work on two kinds of Issues: those already labeled with your `doing:` label, or those labeled `ready` with nobody else's `doing:` label.
- When claiming, remove `ready`, add your own `doing:` label, and comment "I'll take it".
- An Issue can have only one `doing:` label at a time. `ready` and `doing:` are never kept together.
- If there is no Issue you can work on, stop; don't go looking for other work on your own. Exception: if the task description has clearly assigned this work, you may start it and link the Issue once it is added.
- If you see abnormal labels (no label, someone else's `doing:`, two `doing:` labels), comment on the Issue explaining this, with `@coordinator` on the first line, then wait. Don't change someone else's labels yourself.
- On some platforms, AIs don't have permission to change labels or write comments. For such members, the coordinator handles Issue operations for them; they only push branches, open PRs, and write handoffs.

### Moving forward on your own (without waiting to be assigned)

Once each AI member knows the latest direction, it doesn't wait to be assigned; it moves its own line of work forward to "a finished result the owner can review directly". How:

- Pick up tasks from the task pool that are labeled `ready` and belong to its own line of work.
- If nothing in the task pool fits, find the next step from the decision log and the goals of its line of work, draft it first, and show the draft to the coordinator or the owner; don't take any external action on its own.

### Describe the finished result when assigning work

Every time work is assigned, state clearly: **what the deliverable is, who reviews it, and when it is due**. For example, "a draft release note ready to send to users, reviewed by the owner, due tomorrow by 12:00", rather than "take care of the release note".

## 4. Issue and PR conventions

### Issues

- One Issue is one task.
- Keep tasks and ideas separate: ideas get the `idea` label and are only recorded, not acted on; once you decide to act on an idea, open a task for it.
- Task Issues use [templates/ISSUE_TEMPLATE/task.md](../templates/ISSUE_TEMPLATE/task.md).
- For anything the owner must decide, use [templates/ISSUE_TEMPLATE/decision.md](../templates/ISSUE_TEMPLATE/decision.md), stating what needs deciding, the options, and which one you recommend. Don't just ask in conversation.

### Labels

For the full list, see [templates/labels.md](../templates/labels.md). Core labels:

| Label | Meaning |
| --- | --- |
| `ready` | Can be picked up |
| `doing:<code>` | A member is working on it, for example `doing:coordinator`, `doing:dev`, `doing:content` |
| `needs-owner-decision` | Waiting for the owner to decide; can exist together with `doing:` |
| `blocked` | Blocked; keep the original `doing:` so nobody else picks it up |
| `task` / `idea` | Separates work to be done from ideas that are only recorded |
| `risk:low` / `risk:medium` / `risk:high` | Risk level |

### Branches

- Don't push to `main` directly. All changes go through branches and PRs.
- Branch names are `prefix/topic`, where the prefix matches the member, for example `coord/` (coordinator), `dev/` (dev), `content/` (content), `owner/` (owner). Prefixes are recorded in the role cards and in `AGENTS.md`.
- The topic is lowercase English or pinyin, with words separated by `-`, and shows what changed.
- If the platform forces a different prefix, follow the platform, and state in the PR which prefix should have been used.

### Commits and PRs

- Commit messages: `type: one-line description`, with type `feat`, `fix`, `docs`, `test`, `ci`, `chore`, or `refactor`.
- One Issue, one branch, one PR; one PR does one thing; the PR description includes `Closes #N`.
- The PR description must include: **what was done, why, evidence, risk level**. Use [templates/github/pull_request_template.md](../templates/github/pull_request_template.md).
- Evidence is test output, command results, or screenshots. "I think it's fine" is not evidence.
- Mark the source on every commit, PR, comment, and handoff, for example `Source: dev` or `【dev】` at the start of a comment.
- Before committing, check `git status`, and don't commit keys, passwords, tokens, card numbers, account information, email addresses, or `.env`.

### Review and merge

| Risk level | Includes | Who can merge |
| --- | --- | --- |
| Low | Docs, copy, comments, no change in behavior | At the start, owner approval is recommended; the owner can delegate this to the coordinator, who merges when checks pass and the review has no blocking issues |
| Medium | Ordinary features, localized fixes, no payment or permissions involved | Owner approval by default; can be delegated to the coordinator in experimental repositories |
| High | Core logic, security, money, credentials, permissions, deleting or migrating data | Must be explicitly approved by the owner |

- The author marks the level in the PR; reviewers may raise it but not lower it. If unsure, mark it high.
- The member who wrote the PR doesn't merge it and doesn't review their own PR.
- Back-and-forth between author and reviewer is limited to two rounds. If there is still disagreement after two rounds, the coordinator decides whether to change the approach, switch people, or pass it to the owner.
- "Delegating" a category depends on records: how many times this category was done, whether checks passed the first time, and whether there was rework after merging. The owner decides to delegate or take it back. Taking it back takes effect immediately.

### Final check checklist

Before merging, the coordinator checks each item; if one is missing, send it back and state what is missing:

- The branch prefix matches the author.
- The PR has "what was done, why, evidence, risk level".
- Automated checks passed. "Couldn't run" doesn't count as passing.
- The risk level is reasonable.
- No keys, accounts, or private data went into the repository.
- `Closes #N` is written if there is a corresponding Issue.
- This handoff has been appended to `docs/handoff.md`.
- The author didn't merge it themselves.

## 5. Handoffs

- At the end of every work session, **append** one entry to the end of `docs/handoff.md`; for the format, see [templates/handoff.md](../templates/handoff.md).
- Each entry has four lines: **what was done, where it stands, next step, blocked on**. If there is nothing to say, write "none".
- Append only; don't edit or delete old entries. If something was written wrong, append a correction.
- At the start of every work session, read the end of the handoff log, at least the last two entries.
- Don't write keys, passwords, accounts, or email addresses in handoffs.
- Use one time zone consistently, and state it in the heading, for example `UTC+9`.

## 6. Approval points

Principle: **internal work moves forward automatically; external actions always queue up and wait for the owner to decide.**

External means anything sent out, promised to others, or paid out. The following always get `needs-owner-decision`, and AIs don't do them on their own:

| Category | Examples |
| --- | --- |
| External contact | Sending email, direct messages, comments, replying to clients or users |
| Publishing externally | Posting, making a repository public, releasing a version, going live |
| Accounts and contracts | Registering accounts, signing contracts, activating services |
| Money | Paying, buying, subscribing, upgrading plans, receiving payments, withdrawing |
| High-risk changes | Core logic, security, permissions, deleting or migrating data |
| Private data | Any handling of personal identity data, personnel records, or customer data |

When asking the owner to decide, the decision card states four things: **what needs deciding, the options, which one is recommended, and what happens if no decision is made**. After the owner replies, record it in the decision log the same day.

The owner can give the team a small budget or explicit authority; the scope of the authority is written in the decision log. Authority not written in the log counts as not given.

## 7. Memory: decision log and daily logs

- **Decision log** `memory/decisions.md`: each time the owner makes a decision, the coordinator records one row that day: date, decision, details, impact. For the format, see [templates/decisions.md](../templates/decisions.md).
- Append only; don't edit old records. If a decision is overturned, add a new row stating "supersedes the entry of YYYY-MM-DD".
- **The decision log is the authoritative record of direction**. If an AI's conversation memory or local drafts disagree with the decision log, the decision log wins.
- **Daily log** `logs/YYYY-MM-DD.md`: records what got done that day, what is blocked, and what to do tomorrow. For the format, see [templates/daily-log.md](../templates/daily-log.md).
- Record only the decisions and progress themselves, not keys, accounts, billing, or private data.

## 8. Daily self-directed progress cycle

Each AI member runs this once a day at a fixed time (for example, in the morning local time):

1. **Read the direction**: read `memory/decisions.md`, check for new decisions, and what they mean for its own line of work.
2. **Check the board**: read the end of `docs/handoff.md`, the open Issues and PRs, and comments that mention it.
3. **Move forward**: move the next step of its line of work forward, to "a finished result the owner can review directly" or a draft ready for review.
4. **Report on the board**: open a PR or put the draft in the agreed place, append a handoff, and write on the Issue where it stands, the next step, and what is blocking.
5. **Queue**: for anything that hits an approval point, write a decision card, add `needs-owner-decision`, and don't do it on its own.

Suggested rhythm (adjust to your team):

| Frequency | What happens | Who |
| --- | --- | --- |
| Daily | Each member moves its own work forward once; the coordinator goes through open PRs and blocked items | Members, coordinator |
| Weekly | Summarize the week's progress, what was merged, what was learned, decision cards waiting for a decision, and suggestions for next week, for the owner to read (about 15–30 minutes) | Coordinator compiles it |
| Monthly | Review direction against the team's goals | Owner and coordinator |

### Circuit breakers

- If automated checks on `main` turn red: stop assigning new work and fix it first.
- If the same thing fails twice: add `blocked`, stop, and include it in the weekly summary.
- Check AI usage and spending once a week; if over budget, slow down.

## 9. Avoiding collisions

- An Issue shouldn't have two people working on it. If you see someone else's `doing:`, stop.
- Before starting, check whether an open PR is already changing the same files (`gh pr diff <number> --name-only`). If there is overlap, comment explaining this, with `@coordinator` on the first line, then wait.
- Don't rewrite someone else's branch to get around a conflict, and don't force-push `main`.

## 10. Security baseline

- Keys, tokens, passwords, card numbers, account information, and email addresses don't go into the repository or into conversations. Keep them in environment variables or the platform's secret manager.
- Personal identity data, personnel records, and customer data don't go into any repository, cloud service, or AI conversation.
- Work materials that don't belong to this project, or that you have no right to use, don't go into the team repository or team conversations. If unsure, stop and ask the owner.
- Once a key has entered the repository, treat it as leaked: first revoke and replace it with the provider, then tell the coordinator and the owner, without pasting the key itself.
- When the same kind of mistake happens a second time, add an automated check (lint, tests, CI) first, then add written rules.

## 11. Related files

- [templates/AGENTS.md](../templates/AGENTS.md)
- [templates/handoff.md](../templates/handoff.md)
- [templates/labels.md](../templates/labels.md)
- [templates/decisions.md](../templates/decisions.md)
- [examples/mini-app-team/](../examples/mini-app-team/README.md) (English example)
- [Chinese original](../../protocol/collaboration.md)
