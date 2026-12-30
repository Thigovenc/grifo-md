# Grifo

> **New: Grifo is no longer just a Markdown reader. It now explores.** Ask it how a real company's product works inside, or to investigate a website, a repository, a process or any subject, and it writes a well-researched `.md` report with sources, technologies, flows and open questions. Then, if you want, it opens that report in the reader. [See an example: Nubank, explored and opened in Grifo.](#example-how-nubank-works-inside)

![Explore mode: the request, the research method, the self-check, and the generated report opened in Grifo](docs/images/explore.gif)

Explore anything into a well-researched Markdown file, then read, understand and highlight it.

Grifo has two modes. **Explore** investigates a company and its app, a repository, a website, a product, a process or any subject and writes a complete `.md` report: the answer first, the parts and how they connect, the languages and technologies, step-by-step flows, a source for every claim and the questions it could not answer. **Read** turns any `.md` (from Grifo or anywhere else: AI answers, specs, plans, architecture docs) into a page that is pleasant to read, with a summary that links back to the text, a mind map, a hand-drawn system diagram for technical documents with animated flows, a presentation mode, side-by-side comparison of versions, highlights and export to PDF or Word. It works as a skill for Claude and as a single HTML file that opens offline in any browser.

*Grifo* is Portuguese for both "highlight" and "griffin". The interface is in English and Portuguese: it follows your browser's language, and the **EN/PT** button switches it. Your documents are never translated, and reports are written in the language you ask in.

![Grifo's reading view: outline on the left, document title and a summary written by Claude](docs/images/reading.png)

## Explore: from a question to a good Markdown file

Ask Claude "how does Nubank work inside", "document this repository", "explore this site and write an md" or "make a markdown report on how X works". Grifo follows a method drawn from how good researchers and documentation tools work:

1. **Questions before searching.** It lists what three to five kinds of readers would ask (who uses it, who builds it, who runs it, who pays, who regulates, who criticizes), the approach of Stanford's [STORM](https://storm-project.stanford.edu/research/storm/).
2. **Outside in, broad to narrow.** For a real company, whose code is private, it pieces the inside together from each kind of public source, searched separately: the engineering blog, conference talks, open-source code, job postings (the most current list of languages and tools), vendor case studies, investor reports, regulators and the product itself. It writes the year next to every technical fact and keeps both sides when sources disagree. For a repository, a bundled script inventories languages, dependencies, entry points, routes, infrastructure, database, API contracts, tests, environment variable names and git history; then it reads the entry points, follows one or two real requests end to end and reads the tests. For other subjects, it goes to primary sources first.
3. **Outline, then writing.** Templates per kind of subject (company or product from the inside, software system, website, process, topic, comparison), inspired by [arc42](https://arc42.org/overview) and [Diátaxis](https://diataxis.fr/).
4. **The bottom line up front, and honest about uncertainty.** A short answer under the title, a source next to every important claim, "(inferred: why)" and "(unconfirmed)" where needed, and an "Open questions" section.
5. **A check before delivery.** A bundled script flags a missing summary, skipped heading levels, empty sections, missing sources, vague wording and broken links.

The file is written to read well in Grifo: headings become the outline and the mind map, `**Name:** description` items become map branches, numbered steps become animated flows, and real `docker-compose` or SQL blocks become diagrams. Reports written this way are in `examples/`: [Nubank](examples/explore-nubank.md), [Wikipedia](examples/explore-wikipedia.md), [a code repository](examples/explore-full-stack-fastapi-template.md) and [the coffee supply chain in Brazil](examples/explore-coffee-supply-chain.md).

| | |
|---|---|
| ![The explored repository drawn as a system, with risks as sticky notes](docs/images/explore-system.png) | ![Mind map of the coffee supply chain report](docs/images/explore-map.png) |

If you only asked to explore, you get the `.md` and an offer to open it in Grifo. Say "explore X and show me in Grifo" to get both.

### Example: how Nubank works inside

The request was *"explore how Nubank works inside and show me in Grifo"*. Grifo researched Nubank's engineering blog, talks by its engineers at QCon and other conferences, its job postings, case studies from its vendors (CNCF, Cockroach Labs, Datomic, Databricks), the Q3 2026 results and the Central Bank of Brazil. It wrote [`examples/explore-nubank.md`](examples/explore-nubank.md), with 41 numbered sources:

- **What it is:** 143 million customers in Brazil, Mexico and Colombia, and a US launch in September 2026, with the quarter's numbers.
- **Languages and technologies:** Clojure services in a hexagonal design, Kafka, Datomic, DynamoDB and CockroachDB, a Flutter app whose screens mostly come from the server, Kubernetes on AWS, Tekton, Spark and Databricks, and nuFormer, its own transaction model.
- **How it fits together:** the whole bank copied into shards, a routing service that finds each customer's shard, and a card authorizer running outside the cloud.
- **Step by step:** a card purchase, opening a screen in the app, finding a customer's shard at login, and sending a Pix.
- **Honest about the gaps:** the purchase flow comes from a 2017 talk, the sources disagree on the authorizer's database and the number of services, and how Pix is wired inside Nubank is not public. All of this is written down.

Then it opened the report in the reader, with a summary linked to the passages and a system diagram with two animated flows: a card purchase and opening a screen.

![Nubank's system drawn from the explored report, at the overview level: the customer and card networks, the app edge, card authorization, core banking per shard, platform, data and AI, and Pix, with risks as sticky notes](docs/images/explore-nubank.png)

## Read: what the page does

![What the reader does: system overview by group, an animated request flow, the sequence view, the database diagram and presentation mode](docs/images/reader.gif)

| | |
|---|---|
| **Summary you can check.** Claude summarizes the document, and every point has a "see in text" link that jumps to and highlights the exact passage it came from. Quotes that do not exist in the document are rejected. | ![A summary link highlighting the original passage in the text](docs/images/see-in-text.png) |
| **Ask the document.** Type a question and Claude answers from the document only, with a "see in text" link after each claim. Links are created only for passages that really exist, and answers stay saved with the document. | ![A question about Spotify answered with links to the passages](docs/images/ask.png) |
| **System diagram.** For technical documents, a hand-drawn, whiteboard-style system design: services, gateways, databases, queues and external APIs, with arrows for calls and events and sticky notes for risks. Click a component to see what it calls, what calls it and the passage that backs it. Drag components to rearrange them. Copy it as Mermaid, save it as an image or open it in Excalidraw. | ![System diagram with the panel of a selected component](docs/images/system-detail.png) |
| **Animated flows.** When the document walks through a request step by step, play it on the diagram: each step lights up its arrow, shows its text and links to the passage. Switch to a sequence diagram with one click. | ![A step of the order flow highlighted on the diagram](docs/images/flow.png) |
| **Overview and detail.** Large systems open as one block per group (backend, data, platform), and a click expands a group. Components the document calls planned are dashed, and deprecated ones are grey and struck through. | ![Overview of Spotify with one block per group](docs/images/overview.png) |
| **Database diagram.** `CREATE TABLE` statements in the document become tables with primary and foreign keys and the lines between them. | ![Tables and foreign keys read from the document's SQL](docs/images/data.png) |
| **Mind map.** Built from headings, lists, tables and code blocks, with search, levels and a focus mode for a single branch. Claude can also build one by topic. | ![Mind map of a launch plan](docs/images/map.png) |
| **Highlights and notes.** Select any passage to highlight it, add a note, copy it or ask Claude to explain it in plain words. Copy all highlights at once, grouped by section. | ![A highlighted passage with a note being written](docs/images/highlights.png) |
| **Present.** Full-screen slides: a cover, the summary, one slide per section and the system diagram. Use the arrow keys. | ![A section shown as a slide](docs/images/present.png) |
| **Compare versions.** Open two versions of a document and see which sections are new, gone or changed, then every changed line. | ![Two versions of a document compared line by line](docs/images/compare.png) |
| **Compare architectures.** When both versions have a system diagram, the **System** tab of the comparison draws one diagram with new components and connections in green, removed ones dashed in red and changed ones in orange, and lists what changed, such as a new technology. | ![Two versions of an architecture compared on one diagram](docs/images/compare-system.png) |
| **Export.** PDF, Word, HTML or Markdown, with the summary, highlights, mind map and system diagram if you want them. | ![Export dialog with format and content options](docs/images/export.png) |
| **Light and dark.** A theme button switches between automatic, light and dark. Works on phones too. | ![System diagram in dark theme](docs/images/dark-theme.png) |
| **English and Portuguese.** The whole interface, exports included, follows the browser's language, and the EN/PT button switches it. | ![A Portuguese document with the interface in Portuguese](docs/images/portuguese.png) |

Also: outline, search, collapsible sections, copy buttons on every section, table and code block, math written as `$...$`, Mermaid diagrams you can enlarge, renaming and reordering headings and list items from the mind map, edits that survive a reload, and several documents open at once.

<p align="center"><img src="docs/images/phone.png" width="300" alt="System diagram on a phone"></p>

## Another example: Spotify

[`examples/how-spotify-works.md`](examples/how-spotify-works.md) describes Spotify's architecture from public engineering posts. Running the skill on it produces a summary linked to the original passages and this system diagram, where every component, sticky note and flow step quotes the document:

![Hand-drawn system diagram of Spotify: apps, gRPC edge, microservices, CDN, Pub/Sub, data pipelines and storage](docs/images/spotify-system.png)

Open [`docs/index.html`](https://github.com/Thigovenc/grifo-md/raw/main/docs/index.html) to explore all the examples.

## Install the skill in Claude

You need a Claude account with code execution turned on. In **Settings > Capabilities**, enable **Code execution and file creation** (newer layouts call it **Create and edit files**). On Team and Enterprise plans, an owner may have to allow skills first.

1. **Download [`grifo.zip`](https://github.com/Thigovenc/grifo-md/raw/main/dist/grifo.zip).** Do not unzip it. If your browser unzips downloads automatically, as Safari can, compress the `grifo` folder again.
2. **Open the upload screen** at [claude.ai/customize/skills](https://claude.ai/customize/skills), or through the menu:
   - If your sidebar shows **Customize**: **Customize > Skills > + > Create skill > Upload a skill**.
   - If your sidebar shows **Plugins**: **Plugins > Add > Upload plugin**.
3. **Choose `grifo.zip`** and make sure the switch next to **grifo** is on.
4. **Try it.** Start a new chat and write "use Grifo to explore how iFood works inside", or attach a `.md` file and write "open this md with Grifo".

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

**In the browser:** download [`docs/index.html`](https://github.com/Thigovenc/grifo-md/raw/main/docs/index.html) (right-click, **Save link as**) and open it. Then click **Open .md**, drop a file on the page or paste the text.

**From the command line:** build a page with your document already inside. It needs Python 3 and nothing else.

```bash
python3 skill/grifo/scripts/build.py document.md -o page.html
```

Use `--lang en` or `--lang pt` to fix the interface language (by default it follows the browser), `--summary` and `--map` to add a summary and a mind map written in Markdown, and `--architecture` to add a system diagram written in JSON (see `examples/order-platform.architecture.json`). The script checks that every passage quoted in the summary, and every component in the diagram, exists in the document, and stops if one does not.

The JSON can also describe step-by-step flows, groups, and planned or deprecated components; see `examples/explore-nubank.architecture.json`.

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
- Explore mode can only reach what Claude can reach in your session: public web pages, files you attach, connected apps and repositories it can clone. For a company's private systems, it can only report what the company and others have published.

## Project layout

```
skill/grifo/
  SKILL.md                  picks the mode: explore or read
  references/               instructions for each mode, and report templates
  assets/reader.html        the reader: interface, mind map and export
  assets/libraries/         bundled libraries
  assets/screen-fonts/      fonts for the interface
  assets/pdf-fonts.json     fonts for PDF export
  scripts/build.py          builds a page from your documents
  scripts/inventory.py      inventories a code repository (explore mode)
  scripts/check.py          checks a written report (explore mode)
  licenses/                 licenses of the bundled libraries and fonts
dist/grifo.zip              the skill, ready to upload
docs/index.html             ready-to-use page with the examples
docs/images/                screenshots and GIFs for this README
examples/                   sample documents
tools/                      build scripts
tests/run_tests.py          browser tests
tests/fixtures/             Portuguese documents used by the tests
```

## Development

Edit `skill/grifo/assets/reader.html`, then rebuild the generated files:

```bash
./tools/build_site.sh          # docs/index.html
./tools/package_skill.sh       # dist/grifo.zip
python3 tools/record_images.py # docs/images (needs Playwright and ffmpeg)
```

Run the tests. They block all network access and fail if the page tries to use it.

```bash
pip install playwright && playwright install chromium
python3 tests/run_tests.py
```

To update a library, change its version in `package.json`, then run `npm install` and `./tools/update_libraries.sh`.

## Third-party licenses

See [THIRD_PARTY_LICENSES.md](THIRD_PARTY_LICENSES.md).
