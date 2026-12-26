# Agent Organization OS (v0)

**English** | [中文](README.zh.md) | [Français](README.fr.md)

> License: MIT License, see [LICENSE](LICENSE).

Help "one person + a team of AI agents" run like a company: **roles, tasks, handoffs, approvals, memory**.

This is not a new multi-agent framework, and it does not call any model. It is a set of **rules and templates that live in your repository**:

- **Roles**: one person is the owner, one AI is the coordinator, and the other AIs split the work by specialty.
- **Tasks**: one Issue per piece of work, stating the deliverable, the reviewer, and the definition of done.
- **Handoffs**: at the end of every work session, append one entry to the handoff log so the next session can continue.
- **Approvals**: external actions, spending money, publishing, and high-risk changes always wait for the owner's approval.
- **Memory**: decisions go into a decision log that everyone reads at the start of each work session, so the team stays on course.

## Contents

- [Quickstart](#quickstart)
- [Who it is for](#who-it-is-for)
- [5-minute setup](#5-minute-setup)
- [Positioning and differences](#positioning-and-differences)
- [Directory map](#directory-map)
- [Design principles (one line each)](#design-principles-one-line-each)
- [Status and license](#status-and-license)

## Quickstart

Clone this repository once, then copy the templates into your own project:

```bash
git clone https://github.com/oneaiteam/agent-org-os.git
cd your-project
bash ../agent-org-os/scripts/init.sh . --lang en
```

The clone and `your-project` are assumed to sit side by side; otherwise replace `../agent-org-os` with the path to the clone. Leave out `--lang en` to copy the Chinese templates. The setup needs bash, Python 3 (the two checkers use only the standard library), and Git (only the append-only check uses Git history). If your project is not a Git repository yet, run `git init` in it first. The rest of the setup is in [5-minute setup](#5-minute-setup).

## Who it is for

At launch, this serves **independent developers who use several AI agents at once**: you keep several AI coding tools or agents open, they each work on their own, don't know each other's progress, and can end up competing to edit the same lines. This system uses files in a Git repository (Issues, PRs, the handoff log, the decision log) as a shared board, so they work by the same rules and you only step in at key points.

Solo operators who use AI for content and operations can use it directly too: just replace the "dev" role with "content" or "operations".

## 5-minute setup

You need: a Git repository (local or on GitHub) and at least one AI tool you already use.

1. **Copy the templates** (about 1 minute). From your project root, run the setup script. The commands below assume this repository was cloned next to your project as `../agent-org-os` (see [Quickstart](#quickstart)); otherwise replace `../agent-org-os` with the path to the clone:

   ```bash
   bash ../agent-org-os/scripts/init.sh .
   ```

   It creates `docs/`, `docs/roles/`, `memory/`, `logs/`, `.github/ISSUE_TEMPLATE/`, and `issues/`, and copies every template into place (9 files). By default it copies the Chinese templates from `templates/`. To use the English templates, add `--lang en`; it then copies the English templates from [`en/templates/`](en/templates/AGENTS.md) into the same locations, and its own messages are in English:

   ```bash
   bash ../agent-org-os/scripts/init.sh . --lang en
   ```

   Existing files are never overwritten; they are skipped and reported. Add `--force` if you do want to overwrite them. The daily log is dated today by default; use `--date YYYY-MM-DD` to choose another date. `--lang` only accepts `zh` or `en`; any other value is an error and the script exits. To do it by hand instead:

   ```bash
   cp ../agent-org-os/en/templates/AGENTS.md ./AGENTS.md
   mkdir -p docs docs/roles memory logs .github/ISSUE_TEMPLATE issues
   cp ../agent-org-os/en/templates/handoff.md ./docs/handoff.md
   cp ../agent-org-os/en/templates/role-card.md ./docs/roles/role-card.md
   cp ../agent-org-os/en/templates/decisions.md ./memory/decisions.md
   sed "1s/YYYY-MM-DD/$(date +%F)/" ../agent-org-os/en/templates/daily-log.md > ./logs/$(date +%F).md
   cp ../agent-org-os/en/templates/ISSUE_TEMPLATE/*.md ./.github/ISSUE_TEMPLATE/
   cp ../agent-org-os/en/templates/github/pull_request_template.md ./.github/
   cp ../agent-org-os/en/templates/labels.md ./.github/labels.md
   ```

   The daily-log line uses `sed` to copy the file and, at the same time, replace the `YYYY-MM-DD` on its first line with today's date (only the first line is changed, as `init.sh` does), so after copying by hand there is no date to fix and the format check passes directly.

2. **Fill in the blanks** (about 2 minutes). Open `AGENTS.md` and fill in the project name, run command, check command, and your team role table (the codes and branch prefixes of the owner, the coordinator, and each specialist).

3. **Define roles** (about 1 minute). Starting from `docs/roles/role-card.md`, write one role card per AI member and keep it in `docs/roles/`. For example, copy it with `cp docs/roles/role-card.md docs/roles/dev.md`, then fill in the role, member code, branch prefix, and responsibilities.

4. **Open the first task** (about 1 minute). Write the first task following `.github/ISSUE_TEMPLATE/task.md`, stating the deliverable, the reviewer, and the definition of done. On GitHub, open it as an Issue; without GitHub, save it as `issues/001-task-name.md`.

5. **Write the first handoff and the first decision** (about 1 minute). Replace the placeholders at the end of `docs/handoff.md` and in `memory/decisions.md` with the first real entries. Write the time in the handoff heading with a time-zone parenthesis such as "(UTC+9)" (do not write "(Asia/Tokyo, UTC+9)").

   In `docs/handoff.md`, replace the placeholder entry dated `YYYY-MM-DD` at the end with the first real entry. Its heading has the form `## YYYY-MM-DD HH:MM (time zone) · who · related Issue/PR`, followed by four lines: what was done, where it stands, next step, and what is blocked (write "none" if there is nothing). In `memory/decisions.md`, replace the placeholder row dated `YYYY-MM-DD` with the first real decision, and state the time zone. The time-zone parenthesis may contain only a UTC/GMT offset or a short time-zone abbreviation, not a place name.

6. **Get the AIs started**. Tell each AI tool: "Read `AGENTS.md` and `memory/decisions.md` at the repository root, and the end of `docs/handoff.md`, before you start." From then on, it appends one handoff entry at the end of every session.

7. **Check the format now and then**. From your project root:

   ```bash
   python3 ../agent-org-os/scripts/check_logs.py .
   ```

   It checks `docs/handoff.md`, `memory/decisions.md`, and `logs/*.md` for required fields, time format, stated time zone, and that times don't go backwards (append-only). Exit code 0 means it passed; 1 means there are problems, each listed with its file and line. It understands both the Chinese templates and the English templates in `en/templates/`.

   Both checkers print their messages in Chinese by default. For English messages, add `--lang en`, or set the environment variable `AGENT_ORG_OS_LANG=en` first; `--lang` takes precedence over the environment variable. The message language is independent of the language of the files being checked.

8. **Check that old records haven't been changed**. The append-only check compares Git history, so commit once locally first (`git add -A` and `git commit`). If your project is a Git repository, run:

   ```bash
   python3 ../agent-org-os/scripts/check_append_only.py .
   ```

   It uses Git history to compare consecutive versions: existing entries in the handoff log and existing rows in the decision log must be kept exactly as they are, at the beginning of the file, and new ones can only be added at the end; existing lines in a daily log must not be changed or deleted, and a daily log file that was once committed must not be deleted. If an old record was modified or deleted, it exits with 1 and lists the file, line, and changed content. Differences in trailing whitespace, blank lines at the start or end of a file, and CRLF line endings are ignored; template placeholders whose date is still `YYYY-MM-DD` in the handoff and decision logs may be deleted or replaced without counting as deleting an old record. If there is no Git history (not a Git repository, no commits yet, or a shallow clone), it explains why and skips the check, exiting with 0.

   **Limits of the append-only check:**
   - If an old record was changed and later changed back between two commits, and the intermediate state was never committed, the check cannot detect it: it only compares committed versions and the current version, so it never sees the intermediate state.
   - If the Git history was rewritten (for example by a rebase or a force push), versions from before the rewrite may no longer be in the history, and modifications or deletions that happened then may be missed.
   - If there is no usable Git history, or the repository is a shallow clone, the check is skipped with exit code 0; skipped does not mean passed.

To see what a finished setup looks like, open [examples/mini-app-team/](examples/mini-app-team/README.md): a fictional team of "one person + 3 AIs" builds a small command-line "reading list" tool, with Issues, handoffs, one review rejection, one decision, and one approval gate. The reading-list code in the example actually runs: from the example directory, run `python3 -m reading_list list`. The example files are in Chinese; an English translation is in [en/examples/mini-app-team/](en/examples/mini-app-team/README.md).

## Runnable starter kit and interactive demo

Besides the templates, this repository includes a small **runnable starter kit**. It does not call any model and uses only the Python standard library (Python 3.9 or newer).

An organization is described by a **blueprint** (`examples/*.json`, or the same content as `.yaml`):

- **roles**: one human owner plus AI roles (chief dispatcher, advisor, editor, business officer, secretary);
- **routing**: which tags send a task to which role, with a fallback route;
- **escalation**: where unrouted, high-risk, blocked or conflicting work goes;
- **approval gates**: external actions, publishing, spending and high-risk work wait for the owner;
- **missions**: each mission lists its tasks, dependencies, risk and expected artifact.

```bash
# Check roles, routing, escalation rules, gates and task dependencies
python3 -m agent_org_os validate examples/one-person-ai-company.json

# Dry-run one mission: decompose, route, approval gates, artifacts
python3 -m agent_org_os simulate examples/one-person-ai-company.json --mission launch-brief

# Export a markdown standup / dispatch board (English, 中文 or Français)
python3 -m agent_org_os board examples/content-factory.json --mission daily-short --lang fr -o board.md

# List missions; YAML blueprints work too
python3 -m agent_org_os missions examples/content-factory.json --lang zh
python3 -m agent_org_os validate examples/one-person-ai-company.yaml
```

A dry run executes, sends and publishes nothing. Gates are shown where they apply and recorded as approved for the simulation. Add `--lang zh` or `--lang fr` to any command. Exit code 0 means success, 1 means the blueprint is invalid or cannot be read.

Example blueprints:

- [`examples/one-person-ai-company.json`](examples/one-person-ai-company.json) (same content in [`examples/one-person-ai-company.yaml`](examples/one-person-ai-company.yaml))
- [`examples/content-factory.json`](examples/content-factory.json)

**Interactive demo:** open [`demo/index.html`](demo/index.html) in a browser. It is a single self-contained file with no external dependency. Pick an organization and a mission, then use Start, Next step, Play and Reset to watch task decomposition, routing, approval gates and artifact outputs. The `中文 / EN / FR` switch changes the page language and remembers it.

Tests:

```bash
python3 -m unittest discover -s tests -v
python3 scripts/check_compliance.py
```

## Positioning and differences

**Positioning: tool-agnostic organizational rules that live in GitHub.** It does not compete with multi-agent platforms on features; it can be used alongside them.

How it differs from common approaches:

- **Organizational rules, not a runtime framework**: frameworks handle how to write and run an agent application; these rules handle how one person gets several existing AI tools to divide work, hand off, and review. No need to switch tools or write code.
- **Not tied to any one AI tool**: cloud and local AI tools work by the same rules, labels, branch prefixes, and handoff format, and share a board made of files in a Git repository. Without GitHub, Markdown files in a local repository serve instead.
- **What a human must approve is written down as rules and graded by risk**: external actions, spending money, publishing, and high-risk changes must be approved by the owner; low-risk internal changes can be delegated to the coordinator.
- **Handoffs and decisions are append-only, in a fixed format**: if something was written wrong, append a correction instead of editing old records, so the next session can find where things stood and why a decision was made.
- **AI members have fixed roles and move forward on their own every day**: each member owns a line of work, doesn't wait to be assigned, and works toward "a finished result the owner can review directly".
- **Comes from a team that actually runs this way**: the rules are distilled from the daily practice of a real "one person + a team of AI agents".

## Directory map

```text
agent-org-os/
├── README.md                     This page: what it is, who it is for, quickstart, 5-minute setup, positioning and differences
├── README.md                  Same as README.md (kept so existing links still work)
├── README.zh.md                  Chinese version of this page
├── README.fr.md                  French version of this page
├── OVERVIEW.md                   One-page summary (Chinese): contents, how to use, known gaps, next steps
├── OVERVIEW.en.md                English version of the one-page summary
├── LICENSE                       MIT License
├── protocol/
│   └── collaboration.md          Collaboration rules: roles, task lifecycle, Issue/PR conventions, handoffs, approvals, memory, daily self-directed progress
├── templates/
│   ├── AGENTS.md                 Rules template for the project root
│   ├── handoff.md                Handoff log template (goes to docs/handoff.md)
│   ├── ISSUE_TEMPLATE/
│   │   ├── task.md               Task Issue template
│   │   └── decision.md           "Owner decision needed" Issue template
│   ├── github/
│   │   └── pull_request_template.md  PR template
│   ├── labels.md                 Label list and commands to create the labels
│   ├── decisions.md              Decision log template
│   ├── daily-log.md              Daily log template
│   └── role-card.md              Role card / task card template
├── en/                           English versions, mirroring the Chinese structure
│   ├── protocol/
│   │   └── collaboration.md      Collaboration rules in English
│   ├── templates/                English versions of the 9 templates (English label names, e.g. ready, doing:dev)
│   └── examples/
│       └── mini-app-team/        English translation of the example's README, Issues, handoffs, decisions, logs, and role cards (the code is shared, in the Chinese example directory)
├── agent_org_os/                 Runnable starter CLI: validate a blueprint, dry-run dispatch, export a board
├── demo/
│   └── index.html                Interactive trilingual demo (中文 / EN / FR), self-contained
├── tests/
│   └── test_agent_org_os.py      Unit and validation tests for the starter CLI
├── scripts/
│   ├── init.sh                   Setup script: copies all templates into a project in one command (Chinese by default; --lang en copies the English templates)
│   ├── check_logs.py             Format checker for the handoff, decision, and daily logs (Chinese and English templates; messages in Chinese by default, --lang en for English)
│   └── check_append_only.py      Uses Git history to check whether old records were modified or deleted (messages in Chinese by default, --lang en for English)
├── .github/
│   └── workflows/
│       └── ci.yml                Basic CI: runs the format check, the append-only check, and the example's tests and smoke run
├── .gitignore                    Ignores files generated by running the example
└── examples/
    ├── one-person-ai-company.json  Blueprint: one human owner + five AI roles
    ├── one-person-ai-company.yaml  Same blueprint in YAML
    ├── content-factory.json        Blueprint: trilingual content factory
    └── mini-app-team/            Fictional example: owner + coordinator + dev + content, 4 days, with runnable reading-list code
```

English versions: [collaboration rules](en/protocol/collaboration.md) · templates: [AGENTS.md](en/templates/AGENTS.md), [handoff log](en/templates/handoff.md), [task Issue](en/templates/ISSUE_TEMPLATE/task.md), [decision card](en/templates/ISSUE_TEMPLATE/decision.md), [PR template](en/templates/github/pull_request_template.md), [labels](en/templates/labels.md), [decision log](en/templates/decisions.md), [daily log](en/templates/daily-log.md), [role card](en/templates/role-card.md) · [example](en/examples/mini-app-team/README.md)

## Design principles (one line each)

- **The board is the source of truth**: progress not written in an Issue, PR, handoff, or the decision log is treated as not having happened.
- **Move forward internally, queue external actions for approval**: AI members don't wait to be assigned and work toward "a finished result the owner can review directly"; anything sent out, promised to others, or spent waits for the owner.
- **Evidence before opinion**: saying "done" requires command output, test results, or screenshots.
- **Authors don't approve their own changes**, and the AI that writes code doesn't merge it.
- **Append only, never edit old records**: if a handoff, decision, or log entry is wrong, append a correction.

## Status and license

- Version: v0. Known gaps are listed under "Known gaps" in [OVERVIEW.en.md](OVERVIEW.en.md) (Chinese: [OVERVIEW.md](OVERVIEW.md)).
- License: MIT License, see [LICENSE](LICENSE).
- Language: the templates, rules, and example are written in Chinese, with English versions in [`en/`](en/protocol/collaboration.md): [collaboration rules](en/protocol/collaboration.md), the templates under [`en/templates/`](en/templates/AGENTS.md), and the [example](en/examples/mini-app-team/README.md). If a translation differs from the Chinese original, the Chinese wins.

## Support / Voluntary Tipping

If you would like to support One AI Team's open-source and creative work, you can send a voluntary tip to this single EVM address:

```
0x74c55952496A25f3CA3197BE65645007fe28769F
```

It accepts any token on any EVM-compatible network (for example ETH, USDT, USDC, or any ERC-20 on Ethereum, Arbitrum, Optimism, Polygon, Base, BNB Chain, and others). Please do not send from non-EVM chains such as TRON or Solana.

Tips are purely voluntary and non-refundable, and are not an investment, equity, a donation receipt, or a purchase of goods or services.
