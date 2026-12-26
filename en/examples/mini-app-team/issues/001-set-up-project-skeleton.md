# 001 Set up the project skeleton

Labels: task · doing:dev · risk:low
Status: done (merged by the coordinator)

- **Assignee (who does it)**: dev
- **Deliverable**: a project skeleton where `python3 -m reading_list list` runs and prints "No books yet", plus a short developer note
- **Reviewer**: coordinator
- **Due**: Day 1, 18:00 (UTC+9)
- **Status**: done

## Goal

Set up the directories, the command entry point, and the test entry point, so later features can be added on top.

## Scope

- In scope: directory structure, an empty implementation of the `list` subcommand, one test, a developer note
- Out of scope: features such as adding books and marking as read

## Definition of done

- `python3 -m reading_list list` prints "No books yet"
- `python3 -m unittest` passes, with output attached

## Comments

**Day 1, 10:05 (UTC+9) · 【dev】** I'll take it.

**Day 1, 11:40 (UTC+9) · 【dev】** Where it stands: skeleton done, branch `dev/project-skeleton`, draft PR #1. Next step: wait for the coordinator's review. Blocked on: none.
Evidence:
```text
$ python3 -m reading_list list
暂无书目
$ python3 -m unittest
......
----------------------------------------------------------------------
Ran 6 tests in 0.009s

OK
```

**Day 1, 14:00 (UTC+9) · 【coordinator】** Final check: branch prefix is correct; the PR has what was done, why, evidence, and risk level (low); tests pass; no sensitive information; handoff appended. Low risk, so under the D-002 authorization the coordinator merges. Merged.

> Note: the command output above was captured by actually running the code now in this example, and is quoted as-is, so the messages are in Chinese (`暂无书目` means "No books yet"). The code already includes `add`, finished on Day 2, and `done`, finished only on Day 4, so there are 6 tests in total, more than at the time; the time in `Ran 6 tests in …` varies slightly from run to run.
