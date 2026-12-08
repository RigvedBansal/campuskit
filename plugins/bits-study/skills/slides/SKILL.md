---
name: slides
description: Turn notes or a study guide into a slide deck outline or markdown slides.
---

Make a deck from the user's own material.

1. Ask for the source (folder of PDFs, an existing study guide, or notes) and the audience/length.
2. Extract text from PDFs as in the study-guide skill (pdf_tools.py).
3. Draft the deck as markdown (one slide per `---` section, title + 3-5 bullets, speaker notes under each slide). Save it as a .md file in the source folder.
4. If the user wants a rendered deck, say what is available locally (e.g. marp, pandoc) and use it only if already installed; otherwise deliver the markdown.
5. Ground every slide in the source material; mark uncertain facts [verify].
