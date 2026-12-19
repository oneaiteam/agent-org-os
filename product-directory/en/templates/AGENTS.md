# For the AI members working in this repository

<!-- Copy note: copy this file to the project root, fill in the (fill in …) parts below, and delete this comment. For the full rules, see protocol/collaboration.md in Agent Organization OS; if the two conflict, that page wins. English version of templates/AGENTS.md. -->

## This project

- Project name: (fill in)
- Install: (fill in the command; if you don't know, write "unknown", don't make it up)
- Run: (fill in the command)
- Check: (fill in the test or check command; if there is no automated check yet, write "none yet")
- Full collaboration rules: (fill in the location of protocol/collaboration.md)

## Team roles

| Role | Member code | Branch prefix | In-progress label |
| --- | --- | --- | --- |
| Owner (human) | owner | `owner/` | `doing:owner` |
| Coordinator (AI) | coordinator | `coord/` | `doing:coordinator` |
| Dev (AI) | dev | `dev/` | `doing:dev` |
| Content (AI) | content | `content/` | `doing:content` |

(Add or remove rows to match your team. Each member's responsibilities are in their role card under `docs/roles/`.)

## Starting work

1. Pull the latest `main`: `git switch main && git pull`.
2. Read this file and `memory/decisions.md`, and check for new decisions.
3. Read the end of `docs/handoff.md`, at least the last two entries. If the file doesn't exist, create it from the handoff template, and state in the first entry that there was no handoff record before.
4. Look at the open Issues and PRs, and any comments that mention you.
5. Only work on Issues labeled with your `doing:` label, or labeled `ready`. When you claim a `ready` Issue, remove `ready`, add your `doing:` label, and comment "I'll take it".
6. If there is no such Issue: look at the decision log and the goals of your line of work, draft a next step and show it to the coordinator or the owner; don't expand the scope on your own, and don't do anything external.
7. If a file you need to change already appears in another open PR: leave a comment explaining this, with `@coordinator` on the first line, then wait.

## Working

- Don't push to `main` directly. Create a branch from the latest `main`, named `prefix/topic`.
- One Issue, one branch, one PR; one PR does one thing.
- Commit messages: `type: one-line description` (`feat`, `fix`, `docs`, `test`, `ci`, `chore`, `refactor`).
- Mark the source on commits, PRs, comments, and handoffs, for example by starting a comment with `【dev】`.
- Before committing, check `git status`: don't commit keys, tokens, passwords, card numbers, account information, email addresses, or `.env`.
- Personal identity data, personnel records, and customer data don't go into the repository or into conversations.

## Finishing a work session

1. Push the branch and open or update the PR. The PR states: what was done, why, evidence, and risk level, plus `Closes #N` if there is an Issue.
2. Append one entry to the end of `docs/handoff.md`: what was done, where it stands, next step, blocked on.
3. Comment the same four items and the PR link on the Issue.
4. Don't merge, and don't review your own PR.

## Approval points (must wait for the owner)

External contact (email, direct messages, comments), publishing externally, registering accounts, signing contracts, paying or spending money, high-risk changes, and anything involving private data. When you encounter these, write a decision card (what needs deciding, the options, which one you recommend, and what happens if no decision is made), label the Issue `needs-owner-decision`, and stop and wait.

## Asking someone

- To ask the coordinator: comment on the Issue or PR, with `@coordinator` (a text marker) on the first line and the question on the next line.
- To ask the owner: add `needs-owner-decision` and state clearly what needs deciding. Keep your `doing:` label while waiting.
- If blocked: add `blocked`, keep `doing:`, and state clearly what is blocking you.
