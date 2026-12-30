# Third-party licenses

Grifo bundles the libraries and fonts below. The license texts are in [`skill/grifo/licenses`](skill/grifo/licenses) and travel with the skill.

## Libraries, in `skill/grifo/assets/libraries`

| Library | Version | Used for | License |
|---|---|---|---|
| marked | 18.4.0 | reading Markdown | [MIT](skill/grifo/licenses/marked.txt) |
| DOMPurify | 3.5.0 | removing unsafe HTML | [MPL-2.0 or Apache-2.0](skill/grifo/licenses/dompurify.txt) |
| highlight.js | 11.11.1 | coloring code | [BSD-3-Clause](skill/grifo/licenses/highlight.txt) |
| Mermaid | 11.4.1 | drawing diagrams | [MIT](skill/grifo/licenses/mermaid.txt) |
| pdfmake | 0.2.20 | PDF export | [MIT](skill/grifo/licenses/pdfmake.txt) |
| docx | 9.5.1 | Word export | [MIT](skill/grifo/licenses/docx.txt) |
| Rough.js | 4.6.6 | hand-drawn system diagram | [MIT](skill/grifo/licenses/rough.txt) |
| KaTeX | 0.16.25 | math formulas | [MIT](skill/grifo/licenses/katex.txt) |

These are the distributed builds, copied unmodified from npm. Some of them include dependencies of their own.

## Fonts

| Font | Used for | License |
|---|---|---|
| Figtree | interface and PDF | [SIL OFL 1.1](skill/grifo/licenses/OFL-figtree.txt) |
| Virgil | system diagram | [SIL OFL 1.1](skill/grifo/licenses/OFL-virgil.txt) |
| JetBrains Mono | code, interface and PDF | [SIL OFL 1.1](skill/grifo/licenses/OFL-jetbrainsmono.txt) |
| Noto Emoji | emoji in PDF | [SIL OFL 1.1](skill/grifo/licenses/OFL-notoemoji.txt) |
| DejaVu Sans | symbols in PDF | [free license](skill/grifo/licenses/DejaVu.txt) |

The PDF fonts were reduced to the characters Grifo uses and renamed. The script is `tools/subset_fonts.py`.
