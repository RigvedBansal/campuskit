---
name: mail-check
description: Check Gmail for professor and course mails and summarize what needs attention. Read-only; never sends mail.
---

Check the user's mail for course-related messages.

This skill needs the user's Gmail connected to Claude (a Gmail connector or MCP server). If no Gmail tool is available in this session, say so plainly and stop - do not pretend to have checked.

1. Search the last 24-48 hours for mails from professors and about courses: senders at the campus domain, subjects with course codes (pattern like CHEM F213, PHY F212, MATH F211, HSS F223), and keywords: quiz, compre, makeup, deadline, tutorial, marks, class cancelled, room change.
2. Summarize each relevant mail in one or two lines: who, course, what changed, by when.
3. List what needs the user's action, newest first.
4. If a mail looks like it relates to a deadline, offer to run /bits-core:sync and compare against the rundown.

Rules:
- Read-only. Never send, reply, archive or delete anything.
- If the user asks you to reply to a mail, draft it and show the draft first; send only after they approve the exact words.
