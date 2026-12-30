# Third-party licenses

Grifo bundles the libraries and fonts below. The license texts are in [`skill/grifo/licencas`](skill/grifo/licencas) and travel with the skill.

## Libraries, in `skill/grifo/assets/bibliotecas`

| Library | Version | Used for | License |
|---|---|---|---|
| marked | 18.4.0 | reading Markdown | [MIT](skill/grifo/licencas/marked.txt) |
| DOMPurify | 3.5.0 | removing unsafe HTML | [MPL-2.0 or Apache-2.0](skill/grifo/licencas/dompurify.txt) |
| highlight.js | 11.11.1 | coloring code | [BSD-3-Clause](skill/grifo/licencas/highlight.txt) |
| Mermaid | 11.4.1 | drawing diagrams | [MIT](skill/grifo/licencas/mermaid.txt) |
| pdfmake | 0.2.20 | PDF export | [MIT](skill/grifo/licencas/pdfmake.txt) |
| docx | 9.5.1 | Word export | [MIT](skill/grifo/licencas/docx.txt) |
| Rough.js | 4.6.6 | hand-drawn system diagram | [MIT](skill/grifo/licencas/rough.txt) |
| KaTeX | 0.16.25 | math formulas | [MIT](skill/grifo/licencas/katex.txt) |

These are the distributed builds, copied unmodified from npm. Some of them include dependencies of their own.

## Fonts

| Font | Used for | License |
|---|---|---|
| Figtree | interface and PDF | [SIL OFL 1.1](skill/grifo/licencas/OFL-figtree.txt) |
| Virgil | system diagram | [SIL OFL 1.1](skill/grifo/licencas/OFL-virgil.txt) |
| JetBrains Mono | code, interface and PDF | [SIL OFL 1.1](skill/grifo/licencas/OFL-jetbrainsmono.txt) |
| Noto Emoji | emoji in PDF | [SIL OFL 1.1](skill/grifo/licencas/OFL-notoemoji.txt) |
| DejaVu Sans | symbols in PDF | [free license](skill/grifo/licencas/DejaVu.txt) |

The PDF fonts were reduced to the characters Grifo uses and renamed. The script is `ferramentas/recortar_fontes.py`.
