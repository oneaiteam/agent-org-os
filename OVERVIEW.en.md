# Overview: Agent Organization OS v0 (one page)

[中文](OVERVIEW.md) · **English**

> License: MIT License, see [LICENSE](LICENSE).

## What it is

A set of rules and templates that lets "one person + a team of AI agents" run like a company: **roles, tasks, handoffs, approvals, memory**. It doesn't depend on any particular AI tool and works in any Git repository.

At launch, the product is aimed at **independent developers who use several AI agents at once**.

## What's included

| Part | File | Contents |
| --- | --- | --- |
| Entry points | `README.md`, `README.md` (English), `README.zh.md` (Chinese) | English and Chinese: what it is, who it is for, 5-minute setup, positioning and differences, directory map, status and license |
| Collaboration rules | `protocol/collaboration.md` | Three roles (owner / coordinator / specialists), the four layers of the board, task lifecycle and claiming, Issue/PR conventions, risk levels and merging, handoffs, approval points, decision log, daily self-directed progress cycle, circuit breakers, avoiding collisions, security baseline |
| Templates | `templates/AGENTS.md` | Rules for the project root; fill in the blanks and use |
| | `templates/handoff.md` | Handoff log |
| | `templates/ISSUE_TEMPLATE/task.md` | Task template (assignee, deliverable, reviewer, due time, status) |
| | `templates/ISSUE_TEMPLATE/decision.md` | Decision card asking the owner to decide |
| | `templates/github/pull_request_template.md` | PR template (what was done, why, evidence, risk level, self-check) |
| | `templates/labels.md` | Label list and commands to create the labels |
| | `templates/decisions.md` | Decision log |
| | `templates/daily-log.md` | Daily log |
| | `templates/role-card.md` | Role card / task card |
| Scripts | `scripts/init.sh` | Setup: creates the directories and copies all templates into your project in one command (Chinese by default; `--lang en` copies the English templates) |
| | `scripts/check_logs.py` | Checks the format of the handoff, decision, and daily logs (messages in Chinese by default; `--lang en` for English) |
| | `scripts/check_append_only.py` | Uses Git history to check whether old records in the handoff, decision, and daily logs were modified or deleted (messages in Chinese by default; `--lang en` for English) |
| CI | `.github/workflows/ci.yml` | Basic CI: runs the format check, the append-only check, a trial run of the setup script, and the example's tests and smoke run |
| English version | `en/` | `en/protocol/collaboration.md`, `en/templates/` (9 templates), `en/examples/mini-app-team/` (example notes and documents); the directory layout mirrors the Chinese one |
| Overview | `OVERVIEW.md`, `OVERVIEW.en.md` | This one-page summary and its English version |
| Example | `examples/mini-app-team/` | A fictional team of "owner + coordinator + dev + content" builds a small command-line "reading list" tool over 4 days: 5 tasks / decisions, 11 handoff entries, 3 decisions (including one delegation), one approval gate on publishing, 2 daily logs, 4 role cards, plus **runnable reading-list code and 6 tests** |

The collaboration rules were distilled from how a real "one person + a team of AI agents" actually works: organization-level rules, the collaboration protocol, the Git workflow, review and merging, automatic progress, the north-star goal of the collaboration model, security rules, the memory mechanism, and various templates. They have been rewritten with generic role names, and specific personal names, accounts, tool lists, and internal information have been removed.

## How to use

1. Clone this repository (`git clone https://github.com/oneaiteam/agent-org-os.git`), then from your project root run the setup script (the commands assume the clone sits next to your project; otherwise replace `../agent-org-os` with the path to the clone):

   ```bash
   bash ../agent-org-os/scripts/init.sh .
   bash ../agent-org-os/scripts/init.sh . --lang en    # English templates
   ```

2. Fill in the project details and role table in `AGENTS.md`, and use `docs/roles/role-card.md` as the starting template and write one role card for each AI.
3. Open the first task, stating the deliverable, the reviewer, and the definition of done.
4. Tell each AI: "Read `AGENTS.md`, `memory/decisions.md`, and the end of `docs/handoff.md` before you start."
5. Check the format of the collaboration records from time to time:

   ```bash
   python3 ../agent-org-os/scripts/check_logs.py .
   ```

   If the project is a Git repository, also check whether old records were modified or deleted:

   ```bash
   python3 ../agent-org-os/scripts/check_append_only.py .
   ```

   Add `--lang en` to either checker for English messages. For the English templates or rules, open `en/templates/` and `en/protocol/collaboration.md`.

6. Read `en/examples/mini-app-team/README.md` first and use the example to see how approval gates and handoffs work. In `examples/mini-app-team/`, run `python3 -m reading_list list` and `python3 -m unittest` to try the code.

## Known gaps

- **The format checker only checks format**: it doesn't judge whether the content is true, and it doesn't check Issues, PRs, role cards, or labels.
- **Limits of the append-only check**: it needs Git history and can only detect changes between commits, or between a commit and the working tree. If an old record was changed and then changed back between two commits, and the intermediate state was never committed, the change is not detected. If the history was rewritten (for example by a rebase or a force push), versions from before the rewrite may no longer be in the history, and modifications or deletions made at that time may go undetected. Placeholder lines from the daily log template cannot be rewritten directly once committed. If there is no usable Git history, or the repository is a shallow clone, the check is skipped with exit code 0; skipped does not mean passed. In CI, this step depends on `fetch-depth: 0`.
- **The CI config has run on GitHub Actions and passed**: both the push and pull_request runs passed.
- **A freshly initialized project only has template placeholders**: the placeholder entries (dated `YYYY-MM-DD`) in the handoff and decision logs are skipped by the checkers with a note; delete them once the first real entry is written.
- **Test output in the example's early tasks**: the story now runs to Day 4 and matches the code, but the test output in 001 and 002 was captured by running the final code, so it shows 6 tests, more than at the time; this is noted in the files. When the story ends on Day 4, the intro draft is still waiting for the owner to review it again, and no new decision card has been opened for the intro post.
- **The example uses Markdown instead of GitHub Issues**: it doesn't show real label changes or PR pages on GitHub.
- **Some rules were simplified or adjusted**: for example, changing handoff times from a uniform UTC to "state the time zone", and changing merge authorization to "owner approval at the start, which can be delegated to the coordinator".
- **Limits of the English version**: the reading-list code prints Chinese messages; the English example quotes that output as-is and explains what it means. The CI step names are in Chinese. The translation has not been reviewed by a native speaker. There are also no setup notes for specific AI tools (each uses a different rules file name).
- **The six differences in "Positioning and differences" have not yet been validated with outside users.**
- **License: MIT License.** See [LICENSE](LICENSE).
- Mermaid flowcharts show up only as code blocks in readers that don't support Mermaid.

## Next steps

1. If needed: extend the format check to Issues / decision cards and relative links; have the English reviewed by a native speaker.
2. License: MIT License, see [LICENSE](LICENSE).
