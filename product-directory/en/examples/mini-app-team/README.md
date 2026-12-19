# Example: one person + 3 AIs build a small app (fictional)

[中文原文（Chinese original）](../../../examples/mini-app-team/README.md) · [English README](../../../README.en.md)

> **The team and the collaboration in this example are entirely fictional.** The team, project, dates, and Issue and PR numbers are made up, and only show how the rules work in practice. Members are referred to only by role: owner, coordinator, dev, content.
> **The "reading list" code is real and can be run directly**; see "Running the reading list" below.
> This is an English translation of the Chinese example. The code itself prints Chinese messages.

## Background

- **Project**: a small tool that runs locally, the "reading list": add, list, and mark books as read from the command line.
- **Team**: owner (one person) + coordinator (AI) + dev (AI) + content (AI).
- **Timeline**: Day 1 to Day 4, up to when "mark as read" is merged and all three commands work. For convenience, times are written in `UTC+9`.
- **Issue format**: this team doesn't use GitHub; Issues are Markdown files in the `issues/` directory, with labels written at the top of each file.

## Running the reading list

You need Python 3.8 or newer. It uses only the standard library, so there is nothing to install. The code lives in the Chinese example directory; from `examples/mini-app-team/` run:

```bash
python3 -m reading_list add "示例书 A"     # add a book
python3 -m reading_list list              # list all books and whether they are read
python3 -m reading_list done 1            # mark book number 1 as read
python3 -m reading_list add "书名" --author "作者"   # optional: also record the author
python3 -m unittest                       # run the tests
```

Output from an actual run:

```text
$ python3 -m reading_list add "示例书 A"
已添加：示例书 A
$ python3 -m reading_list list
1. [ ] 示例书 A
共 1 本，已读 0 本
$ python3 -m reading_list done 1
已标记读完：示例书 A
$ python3 -m reading_list list
1. [x] 示例书 A
共 1 本，已读 1 本
```

In English, the messages mean "Added: 示例书 A", "Marked as read: 示例书 A", and "1 book, 0 read" / "1 book, 1 read". `示例书 A` is the book title "Sample book A".

- Data is stored in `reading_list.json` in the current directory; to use another location, set the environment variable `READING_LIST_FILE`. After trying it, you can delete this file to start over.
- In `list`, the number at the start of each line is the book's number, `[ ]` means not read, and `[x]` means read.
- Adding the same book again prints "已存在：…" ("Already exists"), exits with code 1, and doesn't save it twice.
- If `python` on your system is Python 3, you can use `python` instead of `python3`.

## What happened

| Order | Event | Where to look |
| --- | --- | --- |
| 1 | The owner sets the direction: build the command-line version first, no network, no publishing | [memory/decisions.md](memory/decisions.md) D-001 |
| 2 | The coordinator breaks it into 3 tasks, stating deliverables and definitions of done | [issues/001](issues/001-set-up-project-skeleton.md), [002](issues/002-add-and-list-books.md), [003](issues/003-project-intro-draft.md) |
| 3 | Dev claims 001, finishes it, opens a PR, and appends a handoff entry | [docs/handoff.md](docs/handoff.md), entry 1 |
| 4 | The coordinator reviews 001: low-risk docs and skeleton, checks pass; the owner had authorized the coordinator to merge low-risk changes, so the coordinator merges | comments on 001, D-002 |
| 5 | Dev works on 002; the PR is sent back once by the coordinator (missing test evidence), then passes after it is added | comments on [issues/002](issues/002-add-and-list-books.md) |
| 6 | Content works on the 003 intro draft and drafts an intro post on its own initiative, which triggers the **approval gate**: publishing externally needs the owner's approval | [issues/004](issues/004-whether-to-publish-intro-post.md) |
| 7 | The owner decides: **don't publish yet**, wait until the features are done; the coordinator records it in the decision log the same day | the decision in 004, D-003 |
| 8 | The coordinator writes the Day 3 log, summarizing progress and next steps | [logs/2026-01-03.md](logs/2026-01-03.md) |
| 9 | On Day 4, dev finishes "mark as read" (005), with command and test output attached; the coordinator's review passes, and it is merged after the owner approves | [issues/005](issues/005-mark-as-read.md) |
| 10 | The owner reviews the intro draft and asks content to add how to use `done`; content revises it and asks the owner to review again | Day 4 comments on [issues/003](issues/003-project-intro-draft.md) |
| 11 | The coordinator writes the Day 4 log: all three commands work; as D-003 says, the intro post still waits for the intro draft to be reviewed before a decision card is opened | [logs/2026-01-04.md](logs/2026-01-04.md) |

The story ends on Day 4, when all three commands `add`, `list`, and `done` have been finished and merged, which matches the code in the example. 001 and 002 are tasks from Days 1 and 2; the command output in their comments was captured by actually running this final code, so the test count is the final 6, more than at the time; both places have a note.

## Contents

```text
en/examples/mini-app-team/        English translation of the example's documents
├── README.md                     This page
├── AGENTS.md                     The team's root rules (the template, filled in)
├── .github/
│   ├── ISSUE_TEMPLATE/           Copied English Issue templates
│   └── pull_request_template.md
├── issues/                       5 tasks / decisions (Markdown instead of GitHub Issues)
├── docs/
│   ├── handoff.md                Handoff log
│   └── roles/                    4 role cards
├── memory/decisions.md           Decision log (3 decisions, 1 of them a delegation)
└── logs/
    ├── 2026-01-03.md             Daily log for Day 3
    └── 2026-01-04.md             Daily log for Day 4

examples/mini-app-team/           The code (shared by both languages)
├── reading_list/                 Reading list code (Python standard library)
│   ├── __init__.py
│   ├── __main__.py               Entry point for python3 -m reading_list
│   └── cli.py                    The three commands add / list / done
└── tests/
    └── test_reading_list.py      6 tests, run with python3 -m unittest
```

## Checking the format of the collaboration records

From the root of the whole package, check the format of this example's handoff log, decision log, and daily logs (the checker accepts both Chinese and English templates):

```bash
python3 scripts/check_logs.py en/examples/mini-app-team
python3 scripts/check_logs.py --lang en en/examples/mini-app-team   # messages in English
```

## Three things this example is meant to show

1. **Tasks describe the finished result**: every Issue states the deliverable, the reviewer, and the definition of done, so AIs don't keep asking "how far should I go".
2. **Handoffs let the next session continue**: every handoff has "Next step" and "Blocked on".
3. **The approval gate stops external actions**: the content member did nothing wrong by drafting an intro post, but it can only stay a draft until the owner decides.
