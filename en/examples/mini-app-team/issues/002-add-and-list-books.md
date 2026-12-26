# 002 Add and list books

Labels: task · doing:dev · risk:medium
Status: done (merged after the owner approved)

- **Assignee (who does it)**: dev
- **Deliverable**: `add "title"` saves a book to a local file, and `list` lists all books and shows whether each has been read
- **Reviewer**: coordinator (review), owner (merge approval for medium risk)
- **Due**: Day 2, 18:00 (UTC+9)
- **Status**: done

## Goal

Let the reading list actually record books.

## Scope

- In scope: `add`, `list`, data stored in a local JSON file
- Out of scope: marking as read, deleting, online sync

## Definition of done

- After adding two books, `list` shows two books
- Adding the same book again gives a message and doesn't save it twice
- Tests cover both cases above, with output attached

## Comments

**Day 1, 15:10 (UTC+9) · 【dev】** I'll take it.

**Day 2, 10:30 (UTC+9) · 【dev】** Where it stands: `add` and `list` done, PR #2. Next step: wait for review. Blocked on: none.

**Day 2, 11:00 (UTC+9) · 【coordinator】** Sent back: the PR has no test output, only "tested". Please add the output of `python3 -m unittest`, and add a test for adding duplicates.

**Day 2, 13:20 (UTC+9) · 【dev】** Added. Evidence:
```text
$ python3 -m reading_list add "示例书 A"
已添加：示例书 A
$ python3 -m reading_list add "示例书 A"
已存在：示例书 A
$ python3 -m reading_list add "示例书 B"
已添加：示例书 B
$ python3 -m reading_list list
1. [ ] 示例书 A
2. [ ] 示例书 B
共 2 本，已读 0 本
$ python3 -m unittest
......
----------------------------------------------------------------------
Ran 6 tests in 0.009s

OK
```

**Day 2, 14:00 (UTC+9) · 【coordinator】** Second review passed. Risk: medium, so the rules require the owner's approval. Asked the owner to look.

**Day 2, 20:10 (UTC+9) · 【owner】** Merge approved.

**Day 2, 20:30 (UTC+9) · 【coordinator】** Merged, task done.

> Note: the command output above was captured by actually running the code now in this example, and is quoted as-is, so the messages are in Chinese (`示例书 A` = "Sample book A", `已添加` = "Added", `已存在` = "Already exists", `共 2 本，已读 0 本` = "2 books, 0 read"). The code already includes `done`, finished only on Day 4, so there are 6 tests in total, more than at the time; the time in `Ran 6 tests in …` varies slightly from run to run.
