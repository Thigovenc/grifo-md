# Grifo

> **New: Grifo is no longer just a Markdown reader. It now explores.** Ask it to investigate a website, a repository, a product, a process or any subject, and it writes a well-researched `.md` report with sources, flows and open questions. Then, if you want, it opens that report in the reader. [See an example: Wikipedia, explored and opened in Grifo.](#example-exploring-a-website)

![Explore mode: the request, the research method, the self-check, and the generated report opened in Grifo](docs/imagens/explorar.gif)

Explore anything into a well-researched Markdown file, then read, understand and highlight it.

Grifo has two modes. **Explore** investigates a repository, a website, a product, a process or any subject and writes a complete `.md` report: the answer first, the parts and how they connect, step-by-step flows, a source for every claim and the questions it could not answer. **Read** turns any `.md` (from Grifo or anywhere else: AI answers, specs, plans, architecture docs) into a page that is pleasant to read, with a summary that links back to the text, a mind map, a hand-drawn system diagram for technical documents with animated flows, a presentation mode, side-by-side comparison of versions, highlights and export to PDF or Word. It works as a skill for Claude and as a single HTML file that opens offline in any browser.

*Grifo* is Portuguese for both "highlight" and "griffin". The interface is in English and Portuguese: it follows your browser's language, and the **EN/PT** button switches it. Your documents are never translated.

![Grifo's reading view: outline on the left, document title and a summary written by Claude](docs/imagens/leitura.png)

## Explore: from a question to a good Markdown file

Ask Claude to "document this repository", "explore this site and write an md" or "make a markdown report on how X works". Grifo follows a method drawn from how good researchers and documentation tools work:

1. **Questions before searching.** It lists what three to five kinds of readers would ask (who uses it, who runs it, who pays, who regulates, who criticizes), the approach of Stanford's [STORM](https://storm-project.stanford.edu/research/storm/).
2. **Outside in, broad to narrow.** For code, a bundled script inventories languages, dependencies, entry points, routes, infrastructure, database, API contracts, tests, environment variable names and git history. Then it reads the entry points, follows one or two real requests end to end and reads the tests. For the web and other subjects, it goes to primary sources first and records dates for anything that changes.
3. **Outline, then writing.** Templates per kind of subject (software system, website or product, process, topic, comparison), inspired by [arc42](https://arc42.org/overview) and [Diátaxis](https://diataxis.fr/).
4. **The bottom line up front, and honest about uncertainty.** A short answer under the title, a source next to every important claim, "(inferred: why)" and "(not confirmed)" where needed, and an "Open questions" section.
5. **A check before delivery.** A bundled script flags a missing summary, skipped heading levels, empty sections, missing sources, vague wording and broken links.

The file is written to read well in Grifo: headings become the outline and the mind map, `**Name:** description` items become map branches, numbered steps become animated flows, and real `docker-compose` or SQL blocks become diagrams. Three reports written this way are in `exemplos/`: [a website (Wikipedia)](exemplos/explorar-wikipedia.md), [a code repository](exemplos/explorar-full-stack-fastapi-template.md) and [the coffee supply chain in Brazil](exemplos/explorar-cadeia-do-cafe.md).

| | |
|---|---|
| ![The explored repository drawn as a system, with risks as sticky notes](docs/imagens/explorar-sistema.png) | ![Mind map of the coffee supply chain report](docs/imagens/explorar-mapa.png) |

If you only asked to explore, you get the `.md` and an offer to open it in Grifo. Say "explore X and show me in Grifo" to get both.

### Example: exploring a website

The request was *"explore Wikipedia and show me in Grifo"*. Grifo researched the site and its public documentation (Meta-Wiki, Wikitech, the Wikimedia Foundation's financial reports) plus 2026 news, and wrote [`exemplos/explorar-wikipedia.md`](exemplos/explorar-wikipedia.md), in Portuguese: what Wikipedia is, who takes part, the content rules, how a page reaches a reader, how an edit is published and patrolled, the servers and data centers (one cache site is in São Paulo), who pays the bills and what AI is changing. Every claim has a source, inferences are marked, and five open questions are listed at the end, such as the 2025-26 figures the audit report would give.

Then it opened the report in the reader, with a summary linked to the passages and a system diagram with two animated flows: reading a page and publishing an edit.

![Wikipedia's system drawn from the explored report, at the overview level: readers, editors, the community and AI companies, the cache edge and the core data centers, with risks as sticky notes](docs/imagens/explorar-wikipedia.png)

## Read: what the page does

![What the reader does: system overview by group, an animated request flow, the sequence view, the database diagram and presentation mode](docs/imagens/novidades.gif)

| | |
|---|---|
| **Summary you can check.** Claude summarizes the document, and every point has a "ver no texto" link that jumps to and highlights the exact passage it came from. Quotes that do not exist in the document are rejected. | ![A summary link highlighting the original passage in the text](docs/imagens/ver-no-texto.png) |
| **Ask the document.** Type a question and Claude answers from the document only, with a "see in text" link after each claim. Links are created only for passages that really exist, and answers stay saved with the document. | ![A question about Spotify answered with links to the passages](docs/imagens/perguntar.png) |
| **System diagram.** For technical documents, a hand-drawn, whiteboard-style system design: services, gateways, databases, queues and external APIs, with arrows for calls and events and sticky notes for risks. Click a component to see what it calls, what calls it and the passage that backs it. Drag components to rearrange them. Copy it as Mermaid, save it as an image or open it in Excalidraw. | ![System diagram with the panel of a selected component](docs/imagens/sistema-detalhe.png) |
| **Animated flows.** When the document walks through a request step by step, play it on the diagram: each step lights up its arrow, shows its text and links to the passage. Switch to a sequence diagram with one click. | ![A step of the order flow highlighted on the diagram](docs/imagens/fluxo.png) |
| **Overview and detail.** Large systems open as one block per group (backend, data, platform), and a click expands a group. Components the document calls planned are dashed, and deprecated ones are grey and struck through. | ![Overview of Spotify with one block per group](docs/imagens/visao-geral.png) |
| **Database diagram.** `CREATE TABLE` statements in the document become tables with primary and foreign keys and the lines between them. | ![Tables and foreign keys read from the document's SQL](docs/imagens/dados.png) |
| **Mind map.** Built from headings, lists, tables and code blocks, with search, levels and a focus mode for a single branch. Claude can also build one by topic. | ![Mind map of a launch plan](docs/imagens/mapa.png) |
| **Highlights and notes.** Select any passage to highlight it, add a note, copy it or ask Claude to explain it in plain words. Copy all highlights at once, grouped by section. | ![A highlighted passage with a note being written](docs/imagens/marcacoes.png) |
| **Present.** Full-screen slides: a cover, the summary, one slide per section and the system diagram. Use the arrow keys. | ![A section shown as a slide](docs/imagens/apresentacao.png) |
| **Compare versions.** Open two versions of a document and see which sections are new, gone or changed, then every changed line. | ![Two versions of a document compared line by line](docs/imagens/comparar.png) |
| **Compare architectures.** When both versions have a system diagram, the **System** tab of the comparison draws one diagram with new components and connections in green, removed ones dashed in red and changed ones in orange, and lists what changed, such as a new technology. | ![Two versions of an architecture compared on one diagram](docs/imagens/comparar-sistema.png) |
| **Export.** PDF, Word, HTML or Markdown, with the summary, highlights, mind map and system diagram if you want them. | ![Export dialog with format and content options](docs/imagens/exportar.png) |
| **Light and dark.** A theme button switches between automatic, light and dark. Works on phones too. | ![System diagram in dark theme](docs/imagens/tema-escuro.png) |
| **English and Portuguese.** The whole interface, exports included, follows the browser's language. | ![The order flow with the interface in English](docs/imagens/ingles.png) |

Also: outline, search, collapsible sections, copy buttons on every section, table and code block, math written as `$...$`, Mermaid diagrams you can enlarge, renaming and reordering headings and list items from the mind map, edits that survive a reload, and several documents open at once.

<p align="center"><img src="docs/imagens/celular.png" width="300" alt="System diagram on a phone"></p>

## Example

[`exemplos/como-funciona-o-spotify.md`](exemplos/como-funciona-o-spotify.md) describes Spotify's architecture from public engineering posts. Running the skill on it produces a summary linked to the original passages and this system diagram, where every component, sticky note and flow step quotes the document:

![Hand-drawn system diagram of Spotify: apps, gRPC edge, microservices, CDN, Pub/Sub, data pipelines and storage](docs/imagens/spotify-sistema.png)

Open [`docs/index.html`](https://github.com/Thigovenc/grifo-md/raw/main/docs/index.html) to explore it.

## Install the skill in Claude

You need a Claude account with code execution turned on. In **Settings > Capabilities**, enable **Code execution and file creation** (newer layouts call it **Create and edit files**). On Team and Enterprise plans, an owner may have to allow skills first.

1. **Download [`grifo.zip`](https://github.com/Thigovenc/grifo-md/raw/main/dist/grifo.zip).** Do not unzip it. If your browser unzips downloads automatically, as Safari can, compress the `grifo` folder again.
2. **Open the upload screen** at [claude.ai/customize/skills](https://claude.ai/customize/skills), or through the menu:
   - If your sidebar shows **Customize**: **Customize > Skills > + > Create skill > Upload a skill**.
   - If your sidebar shows **Plugins**: **Plugins > Add > Upload plugin**.
3. **Choose `grifo.zip`** and make sure the switch next to **grifo** is on.
4. **Try it.** Start a new chat and write "use Grifo to document how Pix works", or attach a `.md` file and write "open this md with Grifo".

Use the `grifo.zip` linked above, not GitHub's **Code > Download ZIP**. That one contains the whole repository, and Claude will not recognize it as a skill.

**To update,** delete the old version from your skills list and upload the new `grifo.zip`.

### In Claude Code

Copy the skill folder into your personal skills:

```bash
git clone https://github.com/Thigovenc/grifo-md
mkdir -p ~/.claude/skills
cp -r grifo-md/skill/grifo ~/.claude/skills/
```

Start `claude` and type `/grifo`, or just ask it to open a `.md` file. To share the skill with one project only, copy it to `.claude/skills/` inside that project instead.

If you already uploaded the skill to your Claude account, recent versions of Claude Code signed in to the same account load it without this step.

## Use it without Claude

**In the browser:** download [`docs/index.html`](https://github.com/Thigovenc/grifo-md/raw/main/docs/index.html) (right-click, **Save link as**) and open it. Then click **Abrir .md**, drop a file on the page or paste the text.

**From the command line:** build a page with your document already inside. It needs Python 3 and nothing else.

```bash
python3 skill/grifo/scripts/montar.py document.md -o page.html
```

Use `--idioma en` or `--idioma pt` to fix the interface language (by default it follows the browser), `--resumo` and `--mapa` to add a summary and a mind map written in Markdown, and `--arquitetura` to add a system diagram written in JSON (see `exemplos/plataforma-de-pedidos.arquitetura.json`). The script checks that every passage quoted in the summary, and every component in the diagram, exists in the document, and stops if one does not.

The JSON can also describe step-by-step flows, groups, and planned or deprecated components; see `exemplos/como-funciona-o-spotify.arquitetura.json`.

If a document contains a `docker-compose` file, Kubernetes manifests or Terraform, the page builds the system diagram from them on its own. `CREATE TABLE` statements become the database diagram.

## Works offline

All libraries and fonts are bundled with the skill and embedded in every page it builds. There is nothing to install and nothing to download at run time, and the contents of your files stay in your browser. Each page is about 3.5 MB as a result.

The exception is the Claude features. They run only when you click them, and they send the text to Claude.

| Feature | In the browser | Published in Claude |
|---|---|---|
| Reading, mind map, highlights and export | Yes | Yes |
| Summarize, ask, explain, map and draw the system with Claude | No | Yes, using the account of whoever clicks |

## Known limits

- Documents, highlights and edits are saved only in the browser you used.
- PDF export prints emoji in black and white and replaces scripts such as Japanese, Chinese and Arabic with "?". Word and HTML keep them.
- Images hosted on other sites appear as links.
- Explore mode can only reach what Claude can reach in your session: public web pages, files you attach, connected apps and repositories it can clone.

## Project layout

```
skill/grifo/
  SKILL.md                  picks the mode: explore or read
  referencias/              instructions for each mode, and report templates
  assets/leitor.html        the reader: interface, mind map and export
  assets/bibliotecas/       bundled libraries
  assets/fontes-tela/       fonts for the interface
  assets/fontes-pdf.json    fonts for PDF export
  scripts/montar.py         builds a page from your documents
  scripts/inventario.py     inventories a code repository (explore mode)
  scripts/conferir.py       checks a written report (explore mode)
  licencas/                 licenses of the bundled libraries and fonts
dist/grifo.zip              the skill, ready to upload
docs/index.html             ready-to-use page
exemplos/                   sample documents
ferramentas/                build scripts
testes/testar.py            browser tests
```

## Development

Edit `skill/grifo/assets/leitor.html`, then rebuild the generated files:

```bash
./ferramentas/montar_site.sh        # docs/index.html
./ferramentas/empacotar_skill.sh    # dist/grifo.zip
```

Run the tests. They block all network access and fail if the page tries to use it.

```bash
pip install playwright && playwright install chromium
python3 testes/testar.py
```

To update a library, change its version in `package.json`, then run `npm install` and `./ferramentas/atualizar_bibliotecas.sh`.

## Third-party licenses

See [THIRD_PARTY_LICENSES.md](THIRD_PARTY_LICENSES.md).
