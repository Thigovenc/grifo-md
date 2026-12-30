# Templates by subject type

Each template has base questions and an outline. Use it as a starting point: remove what does not apply, merge small sections and add what the subject needs. If the subject mixes types (for example, a product and the system behind it), combine the templates. Headings below are in English; write them in the person's language.

## Software system or repository

Base questions: what does the system do and for whom? Which parts run (services, apps, workers, jobs) and where? How do the parts talk? Where is the data and what is the model? What are the main flows, from request to response? What depends on outside parties (APIs, cloud, queues)? How does it run locally and how does it reach production? Which decisions explain the design? What is changing now? Where are the risks and the technical debt?

```markdown
# <System name>

<Summary: what it is, how it works in essence and what matters most.>

## Context
- **For whom:** ...
- **What it solves:** ...
- **Out of scope:** ...

## Overview
<A short paragraph and, if it helps, a Mermaid diagram of the parts.>

## Components
### <Group, for example Backend>
- **<Component> (<technology>):** what it does. (`path/to/file`)

## Flows
### <Flow name, for example Place an order>
1. <Who> <does what> <to whom>. (`file:line`)

## Data
<Main tables, with the real SQL or schema in a code block.>

## External integrations
| Service | What for | How (protocol) |

## Running and shipping
<Real commands, required environment variables (names only), CI.>

## Architecture decisions
| Decision | Why | Trade-off |

## What is changing
<From git history: most-changed areas, migrations in progress.>

## Risks and technical debt

## Open questions

## Glossary

## Sources
```

## Company or digital product, from the inside

For "how does Spotify / Nubank / iFood / Wikipedia work". The code is private, so the inside comes from what the company and others published.

Base questions: what does it sell, to whom, in which countries, and how big is it now (customers, revenue, with the quarter)? Which languages, databases, clouds and tools does it use, and since when? What are the main parts of the system and how do they talk? How does the most important flow work, step by step (a purchase, a play, an order, a page view)? How does it scale, and how does it ship changes? Which decisions explain the design, and what did they cost? Which outside systems does it depend on (payment networks, regulators, app stores, clouds)? How does it use data and AI? What changed recently? Which sources are old, and which only come from the company or its vendors?

```markdown
# How <Company> works inside

<Summary: what it is, the core of how it works technically and the biggest gap.>

## How this report was made
- **Question:** ...
- **Sources:** engineering blog, talks, job postings, vendor case studies, investor reports, regulators.
- **How to read it:** dates next to technical facts; "(inferred: reason)" for deductions.

## What <Company> is
<Products, countries, and a table of current numbers with the quarter and source.>

## Languages and technologies
| Layer | Technology | What it does there | Source (with year) |

## The parts of the system
### <Group, for example App, Core, Payments, Platform, Data and AI, Outside>
- **<Component> (<technology>):** what it does. ([source, year](https://...))

## How things move through the system
### <Main flow, for example A card purchase>
1. <Who> <does what> <to whom>. ([source, year](https://...))

## Why it is built this way
| Decision | Why | What it costs |

## How they ship and operate
<Deploy frequency, CI/CD, monitoring, incidents, status page.>

## Risks and things to watch
<Including: which sources are old, and which only come from the company or its vendors.>

## Open questions

## Glossary

## Sources
```

## Website, product or service, from the outside

Base questions: what is it, for whom and what problem does it solve? What are the main features and how is it used? How much does it cost and how does it charge? How does it compare with alternatives? Who is behind it (company, size, history)? Which limits, terms and policies matter (data, cancellation)? What changed recently? How does it work inside, if there is public information? (If that is the main question, use the template above.)

Outline: Summary · What it is and for whom · Main features · How it is used (typical flow as a numbered list) · Plans and prices (table with date) · Alternatives (comparison table) · Company and history · Terms, data and privacy · Recent changes · How it works inside (if known) · Strengths and weaknesses · Open questions · Sources.

## Process, operation or organization

Base questions: what is the goal of the process, and where does it start and end? Who takes part and what is each one's role? What are the steps, decisions and exceptions? Which documents, systems and deadlines are involved? Which rules or laws apply? How much does it cost and how long does it take? Where does it usually go wrong?

Outline: Summary · Goal and boundaries · Participants (list with **Name:** role) · Steps (numbered list by phase) · Exceptions and special cases · Documents and systems · Rules and deadlines (table) · Costs and times · Common problems and how to avoid them · Open questions · Sources.

## Subject, topic or field of study

Base questions: what is the definition in a few words? Where does it come from (short history)? What are the central ideas and how do they connect? How does it work in practice, with an example? Which numbers and facts matter? Where do experts disagree? What are the common misconceptions? Where to keep studying?

Outline: Summary · Definition · Context and history · Central concepts (one subsection per concept) · How it works in practice (step-by-step example) · Numbers that matter (table with source and date) · Debates and disagreements (each side with its best argument) · Common misconceptions · Going further · Glossary · Open questions · Sources.

## Comparison or market analysis

Base questions: what exactly is being compared, and by which criteria? Which options matter today? How does each one do on each criterion, with a source? Which profile is each option best for? What changes fast and needs rechecking?

Outline: Summary with the recommendation or the overall picture · Criteria and why they matter · Options (one subsection per option, with **Strength:** and **Weakness:**) · Comparison table · Which to choose in each case · What to check before deciding · Open questions · Sources.
