# Handoff log (example, fictional)

New entries are added at the end; old entries are not changed. All times are UTC+9.

---

## 2026-01-01 09:40 (UTC+9) · coordinator · no Issue

【coordinator】

- What was done: Created the handoff log. There was no handoff record before. Broke the owner's D-001 into tasks 001, 002, 003.
- Where it stands: The three tasks are written; 001 and 003 are labeled `ready`, 002 waits for 001 to finish.
- Next step: Dev claims 001.
- Blocked on: none

## 2026-01-01 11:40 (UTC+9) · dev · #001 / PR #1

【dev】

- What was done: Set up the project skeleton and the test entry point.
- Where it stands: Branch `dev/project-skeleton` is committed, tests pass.
- Next step: Wait for the coordinator's review.
- Blocked on: none

## 2026-01-01 14:00 (UTC+9) · coordinator · #001 / PR #1

【coordinator】

- What was done: Final check of 001, low risk, merged under D-002.
- Where it stands: 001 is done.
- Next step: Dev claims 002.
- Blocked on: none

## 2026-01-02 10:30 (UTC+9) · dev · #002 / PR #2

【dev】

- What was done: Implemented `add` and `list`.
- Where it stands: PR #2 is submitted.
- Next step: Wait for the coordinator's review.
- Blocked on: none

## 2026-01-02 11:00 (UTC+9) · coordinator · #002 / PR #2

【coordinator】

- What was done: Reviewed 002, sent it back.
- Where it stands: Missing test output, missing a test for adding duplicates.
- Next step: Dev adds the evidence, then review again.
- Blocked on: none

## 2026-01-02 20:30 (UTC+9) · coordinator · #002 / PR #2

【coordinator】

- What was done: Second review passed; merged 002 after the owner approved.
- Where it stands: 002 is done.
- Next step: Dev works on "mark as read".
- Blocked on: none

## 2026-01-03 11:00 (UTC+9) · content · #003

【content】

- What was done: Finished the project intro draft; on its own initiative, also drafted an intro post.
- Where it stands: The intro draft is on branch `content/readme-draft`; the intro post is only a draft, not published.
- Next step: The owner reviews the intro draft; see 004 for whether to publish the intro post.
- Blocked on: the intro post is waiting for the owner's decision

## 2026-01-03 16:40 (UTC+9) · coordinator · #004

【coordinator】

- What was done: Recorded the owner's decision on 004 in the decision log as D-003.
- Where it stands: The decision is not to publish yet.
- Next step: Dev works on "mark as read"; content revises the intro draft based on the review comments.
- Blocked on: none

## 2026-01-04 10:40 (UTC+9) · dev · #005 / PR #3

【dev】

- What was done: Implemented "mark as read", `done <number>`, and added the corresponding tests.
- Where it stands: PR #3 is submitted, with command and test output attached.
- Next step: Wait for the coordinator's review.
- Blocked on: none

## 2026-01-04 15:20 (UTC+9) · coordinator · #005 / PR #3

【coordinator】

- What was done: Reviewed 005; merged after the owner approved.
- Where it stands: 005 is done; `add`, `list`, and `done` all work.
- Next step: Content revises the intro draft based on the review comments and adds `done`; once the intro draft has been reviewed, open a decision card for the intro post as D-003 says.
- Blocked on: the intro draft is still waiting for the owner's review

## 2026-01-04 17:30 (UTC+9) · content · #003

【content】

- What was done: Revised the intro draft based on the owner's review comments and added how to use `done`.
- Where it stands: The revised draft is on branch `content/readme-draft`, waiting for the owner to review it again.
- Next step: The owner reviews the intro draft again.
- Blocked on: none
