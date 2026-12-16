# Grifo

Read, understand and highlight huge Markdown files.

So much arrives as `.md` now: AI answers, plans, documentation. Grifo turns that file into a page that is pleasant to read, with an outline, search, a mind map and export. It works as a skill for Claude and as a single HTML file in your browser.

*Grifo* is Portuguese for both "highlight" and "griffin". The interface is in Portuguese for now.

![Grifo's reading view, with a yellow cover, a color-coded outline and a summary](docs/imagens/leitura.png)

## What it does

- **Clean reading:** cover, outline, search, collapsible sections and one color per section.
- **Mind map:** built from the headings and lists, with search and a focus mode for a single branch.
- **Highlights:** select any passage to highlight it, add a note or copy it.
- **Easy copying:** every section, table and code block has its own button and keeps its formatting.
- **Export:** PDF, Word, HTML or Markdown, with the summary, highlights and mind map if you want them.
- **With Claude:** a summary that links to the original passages, plain-language explanations and a mind map organized by topic.

![A document's mind map, with one color per branch](docs/imagens/mapa.png)

## Install the skill in Claude

You need a Claude account with code execution turned on. In **Settings > Capabilities**, enable **Code execution and file creation** (newer layouts call it **Create and edit files**). On Team and Enterprise plans, an owner may have to allow skills first.

1. **Download [`grifo.zip`](https://github.com/Thigovenc/grifo-md/raw/main/dist/grifo.zip).** Do not unzip it. If your browser unzips downloads automatically, as Safari can, compress the `grifo` folder again.
2. **Open the upload screen** at [claude.ai/customize/skills](https://claude.ai/customize/skills), or through the menu:
   - If your sidebar shows **Customize**: **Customize > Skills > + > Create skill > Upload a skill**.
   - If your sidebar shows **Plugins**: **Plugins > Add > Upload plugin**.
3. **Choose `grifo.zip`** and make sure the switch next to **grifo** is on.
4. **Try it.** Start a new chat, attach a `.md` file and write "open this md with Grifo" or "make a mind map of this".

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

Use `--resumo` and `--mapa` to add a summary and a mind map written in Markdown. The script checks that every passage quoted in the summary exists in the document, and stops if one does not.

## Works offline

All libraries and fonts are bundled with the skill and embedded in every page it builds. There is nothing to install and nothing to download at run time, and the contents of your files stay in your browser. Each page is about 3 MB as a result.

The exception is the Claude features. They run only when you click them, and they send the text to Claude.

| Feature | In the browser | Published in Claude |
|---|---|---|
| Reading, mind map, highlights and export | Yes | Yes |
| Summarize, explain and map with Claude | No | Yes, using the account of whoever clicks |

## Known limits

- Documents, highlights and edits are saved only in the browser you used.
- PDF export prints emoji in black and white and replaces scripts such as Japanese, Chinese and Arabic with "?". Word and HTML keep them.
- Images hosted on other sites appear as links.

## Project layout

```
skill/grifo/
  SKILL.md                  instructions for Claude
  assets/leitor.html        the reader: interface, mind map and export
  assets/bibliotecas/       bundled libraries
  assets/fontes-tela/       fonts for the interface
  assets/fontes-pdf.json    fonts for PDF export
  scripts/montar.py         builds a page from your documents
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
