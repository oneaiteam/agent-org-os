# 005 Mark as read

Labels: task · doing:dev · risk:medium
Status: done (merged after the owner approved)

- **Assignee (who does it)**: dev
- **Deliverable**: `done <number>` marks a book as read using the number shown by `list`; `list` shows read books with `[x]` and counts how many have been read
- **Reviewer**: coordinator (review), owner (merge approval for medium risk)
- **Due**: Day 4, 18:00 (UTC+9)
- **Status**: done

## Goal

Let the reading list record which books have been read, so all three commands `add`, `list`, and `done` work.

## Scope

- In scope: `done <number>`, `list` showing whether each book is read and the number read, a message when the number doesn't exist
- Out of scope: deleting, online sync

## Definition of done

- After running `done` on a book, `list` shows that book with `[x]`, and the number read goes up by 1
- When the number doesn't exist, a message is printed and the exit code is not 0
- Tests cover both cases above, with output attached

## Comments

**Day 3, 17:00 (UTC+9) · 【dev】** I'll take it.

**Day 4, 10:40 (UTC+9) · 【dev】** Where it stands: `done` done, PR #3. Next step: wait for review. Blocked on: none.
Evidence:
```text
$ python3 -m reading_list add "示例书 A"
已添加：示例书 A
$ python3 -m reading_list add "示例书 B"
已添加：示例书 B
$ python3 -m reading_list done 1
已标记读完：示例书 A
$ python3 -m reading_list list
1. [x] 示例书 A
2. [ ] 示例书 B
共 2 本，已读 1 本
$ python3 -m reading_list done 9
错误：找不到编号 9 的书，用 list 看看现有编号
$ python3 -m unittest
......
----------------------------------------------------------------------
Ran 6 tests in 0.010s

OK
```

**Day 4, 11:30 (UTC+9) · 【coordinator】** Review passed: every item in the definition of done has matching output; tests pass. Risk: medium, so the rules require the owner's approval. Asked the owner to look.

**Day 4, 15:00 (UTC+9) · 【owner】** Merge approved.

**Day 4, 15:20 (UTC+9) · 【coordinator】** Merged, task done. All three commands `add`, `list`, and `done` work.

> Note: the command output above was captured by actually running the code in this example, and is quoted as-is, so the messages are in Chinese (`已标记读完` = "Marked as read", `错误：找不到编号 9 的书，用 list 看看现有编号` = "Error: no book with number 9, use list to see existing numbers"); the time in `Ran 6 tests in …` varies slightly from run to run. The message from `done 9` is printed to standard error.
