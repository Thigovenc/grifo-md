# How Wikipedia works inside

Wikipedia is a free encyclopedia, written by volunteers and run by a nonprofit, the Wikimedia Foundation. In December 2026 it had 364 language editions and about 69 million articles, with nearly 15 billion page views a month. Inside, it is a fairly simple system with heavy caching: the MediaWiki software, in PHP, with MariaDB databases, runs in two data centers in the United States, and seven cache sites around the world, one of them in São Paulo, serve most pages without reaching the software. Content follows three core rules (neutral point of view, verifiability and no original research) and is watched by human patrollers and bots. The biggest current challenge is artificial intelligence: human visits fell 8% in 2025, while AI companies started paying for high-volume access.

> Explored on December 30, 2026, with wikipedia.org, Meta-Wiki and Wikimedia's technical documentation as primary sources and the press for recent facts. Some technical documents are from earlier years; the date appears next to each one.

## Wikipedia in numbers

| Indicator | Value | Source and date |
|---|---|---|
| Language editions | 364 | Meta-Wiki, Dec 2026 |
| Articles across all editions | 69,046,474 | Meta-Wiki, Dec 2026 |
| Editions with more than 100,000 articles | 77 | Meta-Wiki, Dec 2026 |
| Page views per month | nearly 15 billion | Olhar Digital, Jan 2026 |
| Volunteer editors | about 250,000 | Exame, Jan 2026 |
| Articles in Portuguese | 1,167,488, the 18th largest edition | Wikipedia (en), Mar 2026 |
| Wikimedia Foundation revenue, fiscal year 2024–25 | US$ 205.4 million | Form 990, May 2026 |

([Meta-Wiki](https://meta.wikimedia.org/wiki/Wikipedia/la), [Meta-Wiki in Portuguese](https://meta.wikimedia.org/wiki/Wikipedia/pt), [Olhar Digital](https://olhardigital.com.br/2026/01/15/internet-e-redes-sociais/wikipedia-comemora-25-anos-com-milhoes-de-artigos-e-curiosidades-dos-bastidores/), [Exame](https://exame.com/tecnologia/da-gambiarra-digital-ao-pilar-da-internet-a-wikipedia-em-25-anos/), [Wikiwand](https://wikwiand-revamp.pages.dev/en/Ptwiki), [Meta-Wiki, Form 990](https://meta.wikimedia.org/wiki/IRS_tax_related_information/2024_Wikimedia_Foundation_Form_990_Frequently_Asked_Questions))

## What it is and for whom

- **An encyclopedia anyone can edit:** it started in English on January 15, 2001, and the German edition followed on March 16 of the same year. The Portuguese edition started on May 11, 2001. ([Meta-Wiki](https://meta.wikimedia.org/wiki/Wikipedia/pt), [Wikipedia](https://www.Wikipedia.com/wiki/Portuguese_Wikipedia))
- **For readers:** free, with no ads, among the ten most visited sites in the world. ([Agência Brasil](https://agenciabrasil.ebc.com.br/geral/noticia/2026-01/wikipedia-chega-aos-25-anos-entre-os-10-sites-mais-acessados-do-mundo/), [Brasil de Fato](https://brasildefato.com.br/podcast/brasil-de-fato-entrevista/2026/02/10/ha-25-anos-wikipedia-e-pratica-colaborativa-que-resiste-as-big-techs-mas-pressao-continuara-aponta-especialista/))
- **For reusers:** the text can be copied and adapted, including for commercial use, with attribution and under the same license. Since 2023, new edits use CC BY-SA 4.0, alongside the GFDL. ([Creative Commons](https://creativecommons.org/2023/06/29/wikipedia-moves-to-cc-4-0-licenses/), [Wikipedia](https://en.wikipedia.com/wiki/Wikipedia:CFAQ))
- **Sister projects:** the same foundation runs Wikidata, Wikimedia Commons and others. What is not an encyclopedia entry (primary sources, news) goes to those projects. ([Simple Wikipedia](https://simple.wikipedia.com/wiki/Wikipedia:5))

## Who takes part

- **Volunteer editors:** write and review the articles, without pay. The Portuguese Wikipedia has more than 8,000. ([Canaltech](https://canaltech.com.br/internet/wikipedia-completa-25-anos-como-uma-das-maiores-experiencias-comunitarias-da-web/))
- **Administrators:** volunteers with extra permissions, who can block accounts and delete pages. ([Wikibooks](https://en.wikibooks.org/wiki/MediaWiki_Administrator%27s_Handbook/Recent_Changes_Patrol))
- **Patrollers and bots:** review recent changes and revert vandalism. ([Wikipedia](https://www.Wikipedia.org/wiki/Wikipedia:RCP))
- **Wikimedia Foundation:** hosts the sites, looks after the infrastructure and software and raises the donations. It does not write the articles. (inferred: the foundation is described as the host and volunteers as the writers, in [JB](https://www.jb.com.br/ciencia-e-tecnologia/internet/2026/01/1058204-wikipedia-chega-aos-25-anos-entre-os-10-sites-mais-acessados-do-mundo.html))
- **Local chapters:** such as Wikimedia Brasil, which runs workshops and edit-a-thons. ([Meta-Wiki](https://meta.wikimedia.org/wiki/Wikimedia_Brasil/Report/2025))
- **Donors:** more than 18 million donations in fiscal year 2024–25. ([Meta-Wiki](https://meta.wikimedia.org/wiki/Fundraising/2024-25_Report))
- **Wikimedia Enterprise customers:** companies that pay for high-volume access, such as Google, Amazon, Meta, Microsoft, Mistral AI and Perplexity. ([TechRepublic](https://www.techrepublic.com/article/news-microsoft-meta-amazon-paying-wikipedia/))

## The content rules

- **Five pillars:** Wikipedia is an encyclopedia; it has a neutral point of view; it is free content anyone can use, edit and distribute; editors treat each other with respect; and the rules are not fixed. ([Rowan University](https://libguides.rowan.edu/using_wikipedia), [Dominican University](https://research.dom.edu/wiki/basics))
- **Neutral point of view:** articles do not take sides. They present, fairly and in proportion, all the relevant views published by reliable sources. ([Wikipedia](https://de.wikipedia.org/wiki/en:WP:NPOV))
- **Verifiability:** everything must be checkable in a reliable, published source. What needs a source and has none can be removed. ([Wikipedia](https://www.wikipedia.org/wiki/User:Ocaasi/POL))
- **No original research:** Wikipedia does not publish editors' own ideas, data or analysis, only what was already published elsewhere. ([Wikipedia](https://www.wikipedia.com/wiki/Wikipedia:COPO))
- **Full history:** every previous version of every page is kept, so a mistake can be undone at any time. ([Case Western](https://researchguides.case.edu/wikipedia))
- **Editing needs an account, in Portuguese:** the Portuguese Wikipedia has not accepted edits from unregistered users since 2020. ([Wikiwand](https://www.wikiwand.com/en/articles/Portuguese_Wikipedia))

## How a page reaches the reader

1. The reader's browser asks Wikimedia's DNS where the site is, and the geographic DNS points to the nearest cache site. ([Meta-Wiki](https://meta.wikimedia.org/wiki/Wikimedia_servers/cs))
2. A load balancer (LVS) receives the request and hands it to a cache server. ([Wikitech, 2022](https://webcf.waybackmachine.org/web/20220420173649/https://wikitech.wikimedia.org/wiki/Caching_overview))
3. On the cache server, Apache Traffic Server opens the secure connection and passes the request to an in-memory Varnish cache, which keeps pages for a few seconds to absorb traffic spikes. ([Wikitech, 2022](https://webcf.waybackmachine.org/web/20220420173649/https://wikitech.wikimedia.org/wiki/Caching_overview))
4. If Varnish does not have the page, it goes to a second cache, on disk, also in Apache Traffic Server, which keeps pages for up to 24 hours. ([Wikitech, 2022](https://webcf.waybackmachine.org/web/20220420173649/https://wikitech.wikimedia.org/wiki/Caching_overview))
5. Only when no cache has the page does the request travel to the core data center, where MediaWiki builds the HTML. To do so it uses the parser cache (text already converted, kept for 22 days) and, if needed, the MariaDB database. ([Wikitech, 2022](https://webcf.waybackmachine.org/web/20220420173649/https://wikitech.wikimedia.org/wiki/Caching_overview), [Meta-Wiki](https://meta.wikimedia.org/wiki/Servers))
6. Images and thumbnails come another way, through the "upload" cache cluster, which serves the files kept in Swift storage. ([Wikitech, 2022](https://webcf.waybackmachine.org/web/20220420173649/https://wikitech.wikimedia.org/wiki/Caching_overview), [Meta-Wiki](https://meta.wikimedia.org/wiki/Wikimedia_servers/tl))

## How an edit is published and watched

1. The editor opens the page, changes the text and saves. MediaWiki writes the new version to the MariaDB database, without deleting the earlier ones. (inferred: the history keeps every version, according to [Case Western](https://researchguides.case.edu/wikipedia), and MariaDB holds the structured data, according to [Meta-Wiki](https://meta.wikimedia.org/wiki/Servers))
2. MediaWiki tells the caches to drop the old version of the page, and the parser cache stops being valid because the revision changed. ([Wikitech, 2022](https://webcf.waybackmachine.org/web/20220420173649/https://wikitech.wikimedia.org/wiki/Caching_overview))
3. The edit shows up on the recent changes page, where volunteer patrollers check what came in. ([Wikipedia](https://en.wikipedia.org/wiki/Vandalism_on_Wikipedia))
4. On the English Wikipedia, the bot ClueBot NG gives each edit a probability of being vandalism, with a neural network, and reverts on its own the ones above the threshold. ([Wikipedia](https://EN.wikipedia.com/wiki/User:ClueBot_NG/FAQ))
5. If the edit is vandalism, anyone can go back to the previous version from the history, and administrators can block those who keep at it. ([Wikipedia](https://www.wikipedia.com/wiki/Wikipedia:CUV), [Wikibooks](https://en.wikibooks.org/wiki/MediaWiki_Administrator%27s_Handbook/Recent_Changes_Patrol))

## The system inside

### Software

- **MediaWiki (PHP and JavaScript):** Wikipedia's software, about 70% PHP and 30% JavaScript. ([Meta-Wiki](https://meta.wikimedia.org/wiki/Hardware))
- **MariaDB:** holds the structured data since 2013. Wikis are grouped into clusters, each served by several servers replicated from a primary server. ([Meta-Wiki](https://meta.wikimedia.org/wiki/Servers))
- **Memcached:** keeps the results of queries and computations so they are not repeated. ([Meta-Wiki](https://meta.wikimedia.org/wiki/Hardware))
- **OpenSearch (CirrusSearch):** full-text search. ([Meta-Wiki](https://meta.wikimedia.org/wiki/Hardware))
- **Swift:** file storage, such as images. ([Meta-Wiki](https://meta.wikimedia.org/wiki/Wikimedia_servers/tl))

### Delivery

- **gdnsd:** the geographic DNS, which sends each reader to the nearest data center. ([Meta-Wiki](https://meta.wikimedia.org/wiki/Wikimedia_servers/cs))
- **LVS and PyBal:** load balancing and the monitoring that takes failing servers out of rotation. ([Meta-Wiki](https://meta.wikimedia.org/wiki/Hardware))
- **Varnish and Apache Traffic Server:** the caches in front of the application servers. ([Meta-Wiki](https://meta.wikimedia.org/wiki/Wikimedia_servers/tl))
- **Debian:** the operating system of every server. ([Meta-Wiki](https://meta.wikimedia.org/wiki/Wikimedia_servers/tl))
- **Wikimedia Enterprise:** a paid API for those who use the content in high volume, with per-article lookups and full copies. ([PYMNTS](https://www.pymnts.com/news/artificial-intelligence/2026/amazon-meta-microsoft-join-wikimedia-commercial-platform-ai-training/))

### Data centers

| Code | City | Role |
|---|---|---|
| eqiad | Ashburn, Virginia (US) | Application and databases |
| codfw | Carrollton, Texas (US) | Application and databases |
| esams | Amsterdam (Netherlands) | Cache |
| ulsfo | San Francisco (US) | Cache |
| eqsin | Singapore | Cache |
| drmrs | Marseille (France) | Cache |
| magru | São Paulo (Brazil) | Cache |

There are seven: three in the United States, two in Europe, one in Asia and one in South America. ([Meta-Wiki](https://meta.wikimedia.org/wiki/Hardware), [Meta-Wiki](https://meta.wikimedia.org/wiki/Wikimedia_servers/cs))

## Who pays the bill

- **Revenue:** in fiscal year 2024–25 (July 2024 to June 2025), the Wikimedia Foundation had US$ 205.4 million in revenue. That was US$ 187.6 million in donations and grants, US$ 7.2 million in investments and US$ 10.6 million from other sources, including Wikimedia Enterprise. ([Meta-Wiki, Form 990](https://meta.wikimedia.org/wiki/IRS_tax_related_information/2024_Wikimedia_Foundation_Form_990_Frequently_Asked_Questions))
- **Donations:** the fundraising campaign raised US$ 184.5 million, in more than 18 million donations, 8% more than the year before. ([Meta-Wiki](https://meta.wikimedia.org/wiki/Fundraising/2024-25_Report))
- **Where it goes:** in the 2024–25 plan, infrastructure got US$ 92.8 million, 49.2% of the budget. ([Meta-Wiki](https://meta.wikimedia.org/wiki/Wikimedia_Foundation_Annual_Plan/2024-2025/Budget_Details))
- **Endowment:** the Wikimedia Endowment, separate from the foundation, had US$ 33.1 million in revenue the same year, mostly from investments. ([Meta-Wiki](https://meta.wikimedia.org/wiki/Wikimedia_Endowment_reports/Financial/Audits/2024-2025_-_frequently_asked_questions))

## Wikipedia and artificial intelligence

- **Fewer human visits:** in 2025 the foundation noticed a spike of traffic that looked human, coming mainly from Brazil, and found it was disguised bots. After fixing detection, human visits came out 8% lower than in 2024. ([Boing Boing](https://boingboing.net/2025/10/17/wikipedia-losing-traffic-to-ai.html), [Computing](https://www.computing.co.uk/news/2025/ai/wikipedia-reports-traffic-drop))
- **The reason given:** search engines that answer directly with AI instead of sending the reader to the site, and people getting information on social networks. ([Computing](https://www.computing.co.uk/news/2025/ai/wikipedia-reports-traffic-drop))
- **The response:** at the 25th anniversary, in January 2026, the foundation announced Amazon, Meta, Microsoft, Mistral AI and Perplexity as Wikimedia Enterprise customers, alongside Google, a customer since 2022. ([Constellation Research](https://www.constellationr.com/insights/news/wikimedia-enterprise-adds-more-llm-providers), [DeepLearning.AI](https://www.deeplearning.ai/the-batch/wikimedia-foundation-strikes-deals-with-amazon-meta-microsoft-mistral-ai-and-perplexity))
- **What is being bought:** fast, high-volume access, not exclusivity. The content stays free for everyone. ([TechBloat](https://www.techbloat.com/?p=1902914))
- **Who is missing:** in October 2026, the CEO, Bernadette Meehan, said OpenAI and Anthropic are not among the announced customers. ([Axios](https://www.axios.com/2026/10/02/wikipedia-ceo-ai-traffic-loss))

## Risks

- **Dependence on donations:** almost all revenue comes from donations, and fewer human visits mean fewer people seeing the donation appeals. (inferred: donations are most of the revenue and visits fell, as the sections above show)
- **Bots and scrapers:** bots that imitate people overload the infrastructure and distort the statistics. ([Computing](https://www.computing.co.uk/news/2025/ai/wikipedia-reports-traffic-drop))
- **Few volunteers per language:** about 250,000 editors worldwide, and a little over 8,000 in Portuguese, look after tens of millions of articles. ([Exame](https://exame.com/tecnologia/da-gambiarra-digital-ao-pilar-da-internet-a-wikipedia-em-25-anos/), [Canaltech](https://canaltech.com.br/internet/wikipedia-completa-25-anos-como-uma-das-maiores-experiencias-comunitarias-da-web/))
- **Political pressure and disinformation:** the encyclopedia has become a priority target for those who dispute science and history, according to an expert interviewed by Brasil de Fato. ([Brasil de Fato](https://brasildefato.com.br/podcast/brasil-de-fato-entrevista/2026/02/10/ha-25-anos-wikipedia-e-pratica-colaborativa-que-resiste-as-big-techs-mas-pressao-continuara-aponta-especialista/))

## Open questions

- What are the numbers for fiscal year 2025–26, which ended in June 2026? The audit has been published, but it could not be opened. See the financial reports on Meta-Wiki.
- Is the cache architecture still the one described in 2022? The Wikitech page with the current design did not open. See the "Caching overview" page on Wikitech.
- How much does Wikimedia Enterprise bring in today? Contract values are not disclosed in the sources read.
- How many active editors does the Portuguese Wikipedia have per month, by the official measure (5 or more edits)? The last number found is from 2016. See Special:Statistics on pt.wikipedia.org.
- What share of Brazilian traffic does the São Paulo cache site serve? It does not appear in the sources read.

## Glossary

- **MediaWiki:** the free software that runs Wikipedia and thousands of other wikis.
- **Cache:** a stored copy of a page, to serve it fast without building it again.
- **Parser cache:** a copy of the article text already converted to HTML.
- **Recent changes patrol:** volunteers who check edits as soon as they come in.
- **Wikimedia Enterprise:** a paid service for high-volume access to the content.
- **CC BY-SA:** a license that allows copying and adapting with attribution, under the same license.

## Sources

All consulted on December 30, 2026.

1. Meta-Wiki, [Wikipedia (number of languages and articles)](https://meta.wikimedia.org/wiki/Wikipedia/la), Dec 2026, and [Portuguese version](https://meta.wikimedia.org/wiki/Wikipedia/pt), Nov 2026.
2. Meta-Wiki, [Wikimedia servers (hardware and software)](https://meta.wikimedia.org/wiki/Hardware), [Servers](https://meta.wikimedia.org/wiki/Servers) and [translated versions](https://meta.wikimedia.org/wiki/Wikimedia_servers/cs).
3. Wikitech, [Caching overview](https://webcf.waybackmachine.org/web/20220420173649/https://wikitech.wikimedia.org/wiki/Caching_overview), archived copy from Apr 2022.
4. Meta-Wiki, [Form 990 for fiscal year 2024–25](https://meta.wikimedia.org/wiki/IRS_tax_related_information/2024_Wikimedia_Foundation_Form_990_Frequently_Asked_Questions), [2024–25 fundraising report](https://meta.wikimedia.org/wiki/Fundraising/2024-25_Report) and [2024–25 budget](https://meta.wikimedia.org/wiki/Wikimedia_Foundation_Annual_Plan/2024-2025/Budget_Details).
5. Wikipedia, [content policies](https://www.wikipedia.com/wiki/Wikipedia:COPO), [neutral point of view](https://de.wikipedia.org/wiki/en:WP:NPOV) and [license](https://en.wikipedia.com/wiki/Wikipedia:CFAQ).
6. Wikipedia, [vandalism](https://en.wikipedia.org/wiki/Vandalism_on_Wikipedia) and [ClueBot NG](https://EN.wikipedia.com/wiki/User:ClueBot_NG/FAQ).
7. Creative Commons, [Wikipedia moves to CC 4.0](https://creativecommons.org/2023/06/29/wikipedia-moves-to-cc-4-0-licenses/), Jun 2023.
8. Traffic drop and AI: [Computing](https://www.computing.co.uk/news/2025/ai/wikipedia-reports-traffic-drop), Oct 2025, and [Axios](https://www.axios.com/2026/10/02/wikipedia-ceo-ai-traffic-loss), Oct 2026.
9. Wikimedia Enterprise: [TechRepublic](https://www.techrepublic.com/article/news-microsoft-meta-amazon-paying-wikipedia/) and [Constellation Research](https://www.constellationr.com/insights/news/wikimedia-enterprise-adds-more-llm-providers), Jan 2026.
10. 25 years: [Agência Brasil](https://agenciabrasil.ebc.com.br/geral/noticia/2026-01/wikipedia-chega-aos-25-anos-entre-os-10-sites-mais-acessados-do-mundo/), [Olhar Digital](https://olhardigital.com.br/2026/01/15/internet-e-redes-sociais/wikipedia-comemora-25-anos-com-milhoes-de-artigos-e-curiosidades-dos-bastidores/), [Canaltech](https://canaltech.com.br/internet/wikipedia-completa-25-anos-como-uma-das-maiores-experiencias-comunitarias-da-web/) and [Exame](https://exame.com/tecnologia/da-gambiarra-digital-ao-pilar-da-internet-a-wikipedia-em-25-anos/), Jan 2026.
