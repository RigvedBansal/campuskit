---
name: study-guide
description: Build a study guide from your own course slides, notes and PYQ PDFs in a folder.
---

Build a study guide from the user's own files.

1. Ask which folder holds the material (slides, notes, PYQs) and what exam it is for (course code, date, open/closed book split if known).
2. Inventory the folder. Install pypdf if needed: `pip install -r ${CLAUDE_PLUGIN_ROOT}/scripts/requirements.txt`.
3. Extract text: `python3 ${CLAUDE_PLUGIN_ROOT}/scripts/pdf_tools.py extract <file> <out.txt>` per PDF, or merge related PDFs first with the `merge` command. Scanned PDFs give no text; tell the user to OCR them (e.g. ocrmypdf) rather than guessing content from filenames.
4. Read the extracted text and write the guide as a markdown file in the folder:
   - topic map from the handout/syllabus if present,
   - per-topic: key ideas, formulas, common PYQ patterns with years,
   - a final-day checklist.
5. Cite which file each section came from, and mark anything uncertain as [verify] instead of filling gaps from memory.
6. Keep quotes from course material short; the guide is for the user's own study.
