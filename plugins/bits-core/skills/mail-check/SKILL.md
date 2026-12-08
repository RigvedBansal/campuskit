---
name: mail-check
description: Check BITS mail for professor and course mails, pull out evals (compre, midsem, quizzes) and propose them for the calendar. Read-only on mail; never sends.
---

Check the user's official BITS mail for course-related messages and evaluations.

This skill needs the user's Gmail connected to Claude (a Gmail connector or MCP server). If no Gmail tool is available in this session, say so plainly and stop - do not pretend to have checked.

1. Search the last 24-72 hours of the BITS inbox for mails from professors and about courses: senders at the campus domain, subjects with course codes (like CHEM F213, PHY F212, MATH F211), and keywords: quiz, compre, comprehensive, midsem, mid-sem, makeup, deadline, tutorial test, marks, class cancelled, room change, seating.
2. Summarize each relevant mail in one or two lines: who, course, what changed, by when.
3. Evaluations -> proposals. For every mail that mentions an evaluation with a date/time (compre, midsem, quiz, tutorial test, makeup), build a proposal:
   `{"course": "CHEM F213", "eval_type": "Compre", "start": "2026-12-12T09:30:00+05:30", "end": "...", "room": "1227", "note": "open book 40 + closed 40", "source": "<mail subject>"}`
   Use Asia/Kolkata offsets. Only propose what the mail actually states; put guesses in "note" marked as guesses.
4. Stage them: `python3 ${CLAUDE_PLUGIN_ROOT}/scripts/evals.py propose '<json>'` (or pipe via stdin with `-`), then show the user the staged list (`evals.py list`) and ASK which to add.
5. Only after the user picks: `python3 ${CLAUDE_PLUGIN_ROOT}/scripts/evals.py approve [uids...]`. Never approve without the user's explicit yes.
6. Compare with the rundown: run /bits-core:today and flag evals from mail that are missing from Nalanda/StudyDeck (and vice versa).

Rules:
- Read-only on the mailbox. Never send, reply, archive or delete anything.
- If the user asks you to reply to a mail, draft it and show the draft first; send only after they approve the exact words.
