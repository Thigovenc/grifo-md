---
name: grifo
description: Grifo explores and reads. Explore mode - researches a system, repository, website, company, app, product, process or subject and writes a complete Markdown (.md) report with sources, parts, flows, technologies and open questions, including how a real company's app works inside (Spotify, Nubank, iFood) from public engineering sources. Read mode - turns a .md into a reading page with a summary linked to the passages, mind map, system diagram, questions to the document, slides and version compare. Use whenever someone asks to document, explore, map or explain something in markdown, asks how a company's system or app works inside, or sends a long .md to read, view, summarize or map, even without naming the skill. Examples - "document this codebase", "explore this site and write an md", "how does Nubank work inside", "open this md", "make a mind map of this", "documenta esse repositório", "explora o iFood". Not for fixing the text of an existing .md or converting it to Word or PDF.
---

# Grifo

Grifo has two modes. The request says which one to use:

| The person wants | Mode | Read before starting |
|---|---|---|
| You to research something and write a .md: "document", "explore", "map out", "write an md about", "how does X work inside", "make a markdown report" | **Explore** | `${CLAUDE_SKILL_DIR}/references/explore.md` |
| To read a .md they already have more easily: "open this md", "make a mind map of this", "this is hard to read" | **Read** | `${CLAUDE_SKILL_DIR}/references/read.md` |
| Both: "explore X and show me in Grifo", "document it and open it in Grifo" | Explore, then Read | both, in that order |

`${CLAUDE_SKILL_DIR}` is this skill's folder. Read only the file of the mode you will use.

If the person only asked to explore, deliver the .md and end with one line offering to open it in Grifo. Do not build the page unless they ask: the .md is the deliverable.

If the person calls the skill without saying what they want: with a .md attached, use Read mode; with no file, ask what they want to explore.

Write in the person's language. These instructions are in English, but a request in Portuguese gets a report and a page in Portuguese.
