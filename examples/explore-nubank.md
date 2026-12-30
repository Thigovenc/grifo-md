# How Nubank works inside

Nubank is a digital bank with 143 million customers in Brazil, Mexico and Colombia. In September 2026 it also opened in the United States. It has no branches: everything happens in one app. The app is written in Flutter, and most of the screens are sent by the backend. Behind the app run thousands of small services written mostly in **Clojure**, a functional language. They talk through **Kafka** events, keep their data mainly in **Datomic**, a database that never overwrites a fact, and run on Kubernetes in AWS. The whole system is copied into "shards", so each customer lives in one copy of the bank. Card purchases are approved by an in-house authorizer that runs outside the cloud. Data and AI sit on Spark and Databricks, with nuFormer, Nubank's own transaction model. The main gap: nearly all public detail comes from Nubank's own engineers, and key talks date from 2017–2020.

## How this report was made

- **Question:** what Nubank does, which languages and technologies it uses, how its systems fit together and how a purchase, a screen and a Pix transfer move through them.
- **Reader:** developers and product people who want to understand a large real-world system.
- **Sources:** Nubank's engineering blog (Building Nubank), talks by Nubank engineers at QCon and other conferences, Nubank job postings, case studies published by its vendors (CNCF, Cockroach Labs, Datomic, Databricks), Nu Holdings' Q3 2026 results and the Central Bank of Brazil. Nothing here comes from inside the company.
- **How to read it:** each claim has its source. Where sources disagree or are old, the text says so. "(inferred: reason)" marks a deduction, and "(unconfirmed)" marks something likely that no source states.

## What Nubank is

- **The company:** Nu Holdings, listed on the New York Stock Exchange as NU. It was founded in Brazil in 2013 ([CNCF](https://www.cncf.io/blog/2020/07/10/how-kubernetes-empowered-nubank-engineers-to-deploy-200-times-a-week/)) and started as a credit card with no fees, followed in real time in the app ([InfoQ](https://www.infoq.com/presentations/nubank-architectural-decisions)).
- **Products:** credit cards, a bank account, Pix, loans, investments and insurance. In Brazil, Pix can be sent by text or voice, by tapping a card terminal or in up to 12 instalments ([Nubank blog](https://blog.nubank.com.br/siglas-do-pix/)).
- **Countries:** Brazil, Mexico and Colombia. Q3 2026 was its first quarter as a bank in Mexico ([Nu Q3 2026 results](https://finviz.com/news/422291/nu-holdings-ltd-reports-third-quarter-2026-financial-results)). Nu US launched on September 10, 2026 with an account paying 3.5% a year, fee-free transfers to Brazil, Mexico and Colombia and a credit card with 1.5% cashback ([Earnings Whispers, Q3 2026](https://www.earningswhispers.com/article/NU/2611122106)).
- **Ranking:** by number of customers, it is the second-largest financial institution in Brazil, after Caixa, with 112 million customers in December 2025 ([Diário do Comércio, citing the Central Bank](https://diariodocomercio.com.br/mix/?p=33268)).

| Number (Q3 2026, quarter ended September 30) | Value | Source |
|---|---|---|
| Customers | 143 million (about 120 million in Brazil, 16.6 million in Mexico, 6.1 million in Colombia) | [Nu Q3 2026 results](https://www.morningstar.com/news/business-wire/20261112222106/nu-holdings-ltd-reports-third-quarter-2026-financial-results) |
| Share of Brazilian adults served | 65% | [Nu Q3 2026 results](https://finviz.com/news/422291/nu-holdings-ltd-reports-third-quarter-2026-financial-results) |
| Monthly activity rate in Brazil | 86.3% | [Nu Q3 2026 results](https://finviz.com/news/422291/nu-holdings-ltd-reports-third-quarter-2026-financial-results) |
| Gross revenue in the quarter | US$ 6.3 billion, up 37% year over year | [Nu Q3 2026 results](https://www.streetinsider.com/dr/news.php?id=27337272) |
| Net income in the quarter | US$ 1.1 billion, a record | [Nu Q3 2026 results](https://finviz.com/news/422291/nu-holdings-ltd-reports-third-quarter-2026-financial-results) |
| Credit portfolio | US$ 41.6 billion, of which US$ 27.2 billion in credit cards | [Nu Q3 2026 results](https://www.streetinsider.com/dr/news.php?id=27337272) |
| Deposits | US$ 47.5 billion | [Nu Q3 2026 results](https://www.morningstar.com/news/business-wire/20261112222106/nu-holdings-ltd-reports-third-quarter-2026-financial-results) |

## Languages and technologies

| Layer | Technology | What it does there | Source |
|---|---|---|---|
| Backend services | **Clojure** on the JVM, with Finagle | Almost every service. New hires are taught Clojure on the job. | [Building Nubank](https://building.nubank.com/working-with-clojure-at-nubank/), [job posting](https://builtin.com/job/senior-software-engineer-colombia/3344263) |
| Service design | Hexagonal architecture (ports and adapters) | Business logic as pure functions, with the database, Kafka and HTTP at the edges | [InfoQ podcast](https://www.infoq.com/podcasts/lucas-cavalcanti-nubank-fintech-clojure/) |
| Messaging | **Apache Kafka** | Events between services and high-volume jobs | [Building Nubank](https://building.nubank.com/working-with-clojure-at-nubank/) |
| Main database | **Datomic** | Transactional data, kept as an append-only history of facts | [InfoQ, 2017](https://www.infoq.com/presentations/nubank-architecture) |
| Other databases | DynamoDB, CockroachDB | DynamoDB alongside Datomic; CockroachDB behind the card authorizer since 2019 | [Building Nubank](https://building.nubank.com/working-with-clojure-at-nubank/), [Cockroach Labs](https://www.cockroachlabs.com/customers/nubank/) |
| Mobile app | **Flutter** (Dart) | One codebase for Android and iOS; all new features are written in it | [Flutter showcase](https://flutter.cn/showcase/nubank/) |
| Screens from the server | BDC and Catalyst | Screens described by the backend in a Clojure DSL and drawn by the app | [InfoQ](https://www.infoq.com/presentations/mobile-server-driven-ui-scale) |
| Cloud | **AWS** | Almost all infrastructure, split into many accounts | [CNCF](https://www.cncf.io/blog/2020/07/10/how-kubernetes-empowered-nubank-engineers-to-deploy-200-times-a-week/) |
| Containers | Kubernetes, now on Amazon EKS | Runs the services | [Speaker Deck, 2024](https://speakerdeck.com/jturolla/scaling-nubank-to-1-deploy-per-minute), [job posting](https://international.nubank.com.br/es/job-page/?id=7658493) |
| Delivery | Tekton | Continuous integration and deployment on Kubernetes | [Speaker Deck, 2024](https://speakerdeck.com/jturolla/scaling-nubank-to-1-deploy-per-minute) |
| Monitoring | Prometheus, Thanos, Grafana, Fluentd | Metrics, dashboards and logs | [CNCF case study](https://www.cncf.io/case-studies/nubank/) |
| Data | Spark, Scala, SQL, Databricks | Pipelines and analysis over the data copied out of the services | [Building Nubank](https://building.nubank.com/how-nubank-uses-spark-to-process-data/), [Databricks](https://www.databricks.com/dataaisummit/session/how-nubank-migrated-databricks-sql-reducing-costs-40-and-doubling) |
| AI | nuFormer (Transformer models trained on transactions), LLM agents | Credit, fraud, recommendations and customer support | [Building Nubank](https://building.nubank.com/how-nubank-uses-transformers-to-model-financial-habits-at-scale/), [arXiv](https://arxiv.org/abs/2606.08867) |

The bet on Clojure goes deep. In 2020 Nubank bought Cognitect, the company behind Clojure and Datomic, which then ran 2.5 million lines of Clojure in 500 services on more than 2,000 Datomic servers ([Cognitect](https://cognitect.com/blog/2020/07/23/Cognitect-Joins-Nubank)). Rich Hickey kept leading Clojure, which stayed open source ([Building Nubank](https://building.nubank.com/nubank-acquires-cognitect-press-release)).

## The parts of the system

### Customer edge

- **Nubank app (Flutter):** the only way in for customers. It shows the card limit and balance in real time ([InfoQ, 2017](https://www.infoq.com/presentations/nubank-architecture)).
- **Catalyst (server-driven screens):** the app carries a small interpreter that receives each screen as JSON written in a little Lisp-like language and turns it into Flutter widgets. Teams write screens in a Clojure DSL. More than 14,000 screens exist, over 90% of the app runs on this, and a change reaches customers in minutes instead of 4–5 weeks ([InfoQ](https://www.infoq.com/presentations/mobile-server-driven-ui-scale)).
- **Screen providers:** backend services, one per team, that answer requests such as `/api/screens/<id>` with a screen ([InfoQ](https://www.infoq.com/presentations/mobile-server-driven-ui-scale)).

### Core banking

- **Microservices (Clojure):** more than 4,000 on Kubernetes in 2025 ([Building Nubank, 2025](https://building.nu.com/managing-cloud-limits/)). A 2026 job posting says over 3,000 ([job posting](https://international.nubank.com.br/es/job-page/?id=7658493)), so the count depends on what is counted.
- **Kafka:** the backbone between services. In 2025 it carried 72 billion events a day, spread over several clusters ([Building Nubank, 2025](https://building.nu.com/managing-cloud-limits/)).
- **Datomic:** the main transactional store. Nubank chose it because it keeps time as a first-class concept, so you can always see what the data looked like at any moment ([Datomic](https://www.datomic.com/nubanks-story.html)). Each shard runs several Datomic transactors in Kubernetes ([Building Nubank, 2025](https://building.nu.com/managing-cloud-limits/)).
- **Double-entry ledger:** every purchase, payment or fee becomes debit and credit entries, and balances are running sums of those entries ([InfoQ, 2017](https://www.infoq.com/presentations/nubank-architecture)).
- **Global routing service:** the one part that is not sharded. It maps an outside identifier, such as a card number, to a customer and their shard ([InfoQ, 2017](https://www.infoq.com/presentations/nubank-architecture)).

### Card authorization

- **Authorizer:** Nubank built its own Mastercard authorizer. It runs in Nubank's own data centers, not in AWS, so purchases keep working even when the cloud has a problem ([InfoQ, 2017](https://www.infoq.com/presentations/nubank-architecture)).
- **Authorizer storage:** in 2017 the authorizer kept its state in memory, with snapshots on disk and S3, rebuilding from the Kafka log ([InfoQ, 2017](https://www.infoq.com/presentations/nubank-architecture)). In 2019 it moved to CockroachDB, run on premises ([Cockroach Labs](https://cockroachlabs-www-prod.netlify.app/blog/nubank)). Which of the two describes it today is not public.

### Platform

- **AWS accounts:** at first everything lived in a few big accounts, nicknamed "Pangeia". Now each business domain or team has its own account, which Nubank calls "continental drift", so a small incident cannot take everything down ([Building Nubank, 2025](https://building.nu.com/managing-cloud-limits/)).
- **Shards ("scalability units"):** complete copies of the bank, each with its own services, databases and Kafka, each holding a different group of customers ([InfoQ, 2017](https://www.infoq.com/presentations/nubank-architecture)). Sharding started in 2016 ([Building Nubank](https://building.nubank.com/10-years-of-engineering-at-nubank-lessons-from-scaling-to-110-million-customers)).
- **Kubernetes:** Nubank first ran its own Kubernetes build on AWS ([CNCF](https://cncf.io/case-study/nubank)). By 2024 it had moved to Amazon EKS and no longer ran self-hosted Kubernetes ([Speaker Deck, 2024](https://speakerdeck.com/jturolla/scaling-nubank-to-1-deploy-per-minute)).
- **Database fleet:** more than 21,000 databases in production in 2026, looked after by five engineers with automation that tracks owners and archives unused databases ([Building Nubank, 2026](https://building.nu.com/how-nubank-distributes-infrastructure-ownership-to-operate-more-than-21-thousand-databases-with-a-lean-team/)).
- **CI/CD:** built on Tekton, it reached about one change in production per minute ([Speaker Deck, 2024](https://speakerdeck.com/jturolla/scaling-nubank-to-1-deploy-per-minute)).

### Data and AI

- **ETL:** data is extracted from Datomic and other sources into S3, processed with Spark and loaded for analysis ([SlideShare, 2018](https://www.slideshare.net/slideshow/ml-meetup-27-data-infrasctructure-and-data-access-in-nubank/129580105)). More than 60,000 datasets receive contributions from over a thousand people every month ([Building Nubank](https://building.nubank.com/a-day-in-the-life-of-an-analytics-engineer-at-nubank/)).
- **Databricks SQL:** Nubank moved 20 million monthly queries from BigQuery to Databricks SQL, for 17,000 users ([Databricks](https://www.databricks.com/dataaisummit/session/how-nubank-migrated-databricks-sql-reducing-costs-40-and-doubling)).
- **nuFormer:** a Transformer model trained on raw transaction sequences, then fine-tuned for credit scoring, fraud and recommendations ([Building Nubank](https://building.nubank.com/how-nubank-uses-transformers-to-model-financial-habits-at-scale/)). It came from Hyperplane, a startup Nubank bought in 2024 ([Building Nubank](https://building.nubank.com/foundation-models-ai-nubank-transformation/)).
- **Customer support agents:** LLM agents answer customers, developed with offline evaluations and LLM judges ([arXiv, 2026](https://arxiv.org/abs/2606.08867)). Testing them against simulated customers cut the time to ship a change from 21.2 to 4.4 days ([FF News, 2026](https://ffnews.com/news/nubank-cuts-ai-agent-update-cycles-from-three-weeks-to-under-five-days-by-testin-240a1aeb)).

### Outside Nubank

- **Card networks:** Mastercard, Visa and others send each purchase from the shop's acquirer to Nubank, the card issuer ([InfoQ, 2017](https://www.infoq.com/presentations/nubank-architecture)).
- **Pix (Central Bank of Brazil):** the instant payment system. The Central Bank runs SPI, which settles transfers between institutions in real time ([Nubank blog](https://blog.nubank.com.br/o-que-e-spi-sistema-de-pagamentos-instantaneos/)). Pix handled 76 billion transactions from January to October 2026 ([Agência Gov](https://agenciagov.ebc.com.br/noticias/202611/pix-celebra-6-anos-como-motor-de-inclusao-e-eficiencia-financeira-em-todo-o-brasil)).

## How things move through the system

### A card purchase

1. The shop's acquirer sends the purchase to the card network, which sends an authorization request to Nubank ([InfoQ, 2017](https://www.infoq.com/presentations/nubank-architecture)).
2. The authorizer receives the request over TCP in Nubank's own data center and approves or declines it ([InfoQ, 2017](https://www.infoq.com/presentations/nubank-architecture)).
3. The authorizer publishes the approved purchase to Kafka ([InfoQ, 2017](https://www.infoq.com/presentations/nubank-architecture)).
4. The global routing service finds which shard the card's customer lives in ([InfoQ, 2017](https://www.infoq.com/presentations/nubank-architecture)).
5. The ledger service in that shard writes the purchase as debit and credit entries in Datomic ([InfoQ, 2017](https://www.infoq.com/presentations/nubank-architecture)).
6. The new available limit flows back through Kafka to every authorizer instance, so the next purchase cannot overspend ([InfoQ, 2017](https://www.infoq.com/presentations/nubank-architecture)).
7. The app shows the purchase and the updated limit bar in real time (inferred: the talk says the limit is real time for customers, but does not describe how the app is told).

### Opening a screen in the app

1. The customer taps something in the app, which asks a screen provider for that screen, for example `/api/screens/<id>` ([InfoQ](https://www.infoq.com/presentations/mobile-server-driven-ui-scale)).
2. The screen provider, owned by the team behind that feature, builds the screen with the Clojure DSL ([InfoQ](https://www.infoq.com/presentations/mobile-server-driven-ui-scale)).
3. The provider returns the screen as JSON expressions ([InfoQ](https://www.infoq.com/presentations/mobile-server-driven-ui-scale)).
4. Catalyst, inside the app, evaluates the expressions into Flutter widgets and caches them on the phone ([InfoQ](https://www.infoq.com/presentations/mobile-server-driven-ui-scale)).

### Finding a customer's shard at login

1. The customer logs in to the app ([InfoQ, 2017](https://www.infoq.com/presentations/nubank-architecture)).
2. The global routing service looks up which shard holds the customer ([InfoQ, 2017](https://www.infoq.com/presentations/nubank-architecture)).
3. The app receives links that point straight at that shard and uses them from then on, so no big routing layer sits in the middle ([InfoQ, 2017](https://www.infoq.com/presentations/nubank-architecture)).

### Sending a Pix

1. The customer confirms a Pix in the app (inferred: same app and screen flow as above).
2. Nubank's services debit the account in the ledger (inferred: from the double-entry design described for cards).
3. Nubank sends the payment to the Central Bank's SPI ([Nubank blog](https://blog.nubank.com.br/siglas-do-pix/)).
4. SPI settles it and passes it to the receiving bank in seconds ([Nubank blog](https://blog.nubank.com.br/o-que-e-spi-sistema-de-pagamentos-instantaneos/)).

## Why it is built this way

| Decision | Why | What it costs |
|---|---|---|
| Clojure and functional code | Small pure functions are easier to test and reason about; Datomic is written in Clojure ([InfoQ podcast](https://www.infoq.com/podcasts/Vitor-Olivier)) | A small hiring pool, so Nubank teaches Clojure to new hires ([job posting](https://builtin.com/job/senior-software-engineer-colombia/3344263)) |
| Datomic, which never overwrites | A bank needs to know what the data said at any moment ([Datomic](https://www.datomic.com/nubanks-story.html)) | Data spread over many databases makes analysis harder, hence the ETL ([Datomic](https://www.datomic.com/nubanks-story.html)) |
| Kafka between services | An immutable log decouples services in logic and in time ([InfoQ, 2017](https://www.infoq.com/presentations/nubank-architecture)) | Kafka lag has to be watched all the time ([InfoQ, 2017](https://www.infoq.com/presentations/nubank-architecture)) |
| Sharding the whole system, not only the database | Database sharding alone did not fix slow batch jobs or Kafka load ([InfoQ, 2017](https://www.infoq.com/presentations/nubank-architecture)) | Every outside event must be routable before customers can move to a new shard ([InfoQ, 2017](https://www.infoq.com/presentations/nubank-architecture)) |
| Card authorizer outside the cloud | Purchases must keep working when AWS has trouble ([InfoQ, 2017](https://www.infoq.com/presentations/nubank-architecture)) | Nubank runs its own data centers for this one part |
| Flutter for mobile | One codebase, and backend engineers became productive on mobile in weeks ([Bitrise](https://bitrise.io/blog/post/scaling-with-flutter-nubank)) | A large migration of older native screens ([Building Nubank](https://building.nubank.com/scaling-with-flutter/)) |
| Screens sent by the server | Changes ship without waiting for app store releases ([InfoQ](https://www.infoq.com/presentations/mobile-server-driven-ui-scale)) | The first load needs a connection ([InfoQ](https://www.infoq.com/presentations/mobile-server-driven-ui-scale)) |

## Risks and things to watch

- **Old sources:** the purchase and shard flows come from a 2017 talk. The base design matches later sources, but details may have changed.
- **One voice:** almost all technical sources are Nubank engineers or its vendors. Vendor case studies tend to show their product at its best.
- **Concentration on AWS:** almost everything runs on one cloud provider, with the card authorizer as the stated exception ([CNCF](https://www.cncf.io/blog/2020/07/10/how-kubernetes-empowered-nubank-engineers-to-deploy-200-times-a-week/)).
- **Growing credit risk:** loans 90 days or more overdue rose to 7.3% of the portfolio in Q3 2026, from 6.9% in Q2 ([Nu Q3 2026 results](https://www.streetinsider.com/dr/news.php?id=27337272)).

## Open questions

- **Authorizer storage today:** in-memory with snapshots (2017) or CockroachDB (2019)? A newer authorizer talk or job posting would settle it.
- **How Pix is wired inside Nubank:** no public source describes the services between the app and SPI. A Building Nubank post or a Central Bank technical document would help.
- **Service count:** 4,000 (2025 blog) or 3,000 (2026 job posting)? The two may count different things (inferred: one is a blog about Kubernetes, the other a team's job posting); only Nubank can say.
- **Mexico, Colombia and the US:** do they run the same stack and shards, or separate copies? Nubank's QCon San Francisco 2026 talk on its global infrastructure may answer this ([QCon SF 2026](https://qconsf.com/presentation/nov2026/architecting-nubanks-global-financial-infrastructure)).
- **Which language models the agents use:** an OpenAI case study names GPT-4o ([OpenAI](https://openai.com/index/nubank/)), but there is no current list.

## Glossary

- **Acquirer:** the company that processes card payments for the shop.
- **Issuer:** the bank that issued the card, here Nubank.
- **Datomic transactor:** the process that accepts all writes to a Datomic database.
- **Shard:** one of several copies of a system, each holding part of the customers.
- **SPI:** Sistema de Pagamentos Instantâneos, the Central Bank system that settles Pix.

## Sources

Consulted on December 30, 2026.

1. [Nu Holdings Q3 2026 results (Business Wire via Morningstar)](https://www.morningstar.com/news/business-wire/20261112222106/nu-holdings-ltd-reports-third-quarter-2026-financial-results)
2. [Nu Holdings Q3 2026 results (Finviz)](https://finviz.com/news/422291/nu-holdings-ltd-reports-third-quarter-2026-financial-results)
3. [Nu Holdings Q3 2026 results (StreetInsider)](https://www.streetinsider.com/dr/news.php?id=27337272)
4. [Nu US launch (Earnings Whispers)](https://www.earningswhispers.com/article/NU/2611122106)
5. [Edward Wible and Rafael Ferreira, Nubank architecture, QCon San Francisco 2017 (InfoQ)](https://www.infoq.com/presentations/nubank-architecture)
6. [Lucas Cavalcanti, Nubank architectural decisions (InfoQ)](https://www.infoq.com/presentations/nubank-architectural-decisions)
7. [Lucas Cavalcanti podcast (InfoQ)](https://www.infoq.com/podcasts/lucas-cavalcanti-nubank-fintech-clojure/)
8. [Vitor Olivier podcast (InfoQ)](https://www.infoq.com/podcasts/Vitor-Olivier)
9. [Rafael Ring, Mobile server-driven UI at scale (InfoQ)](https://www.infoq.com/presentations/mobile-server-driven-ui-scale)
10. [Working with Clojure at Nubank (Building Nubank)](https://building.nubank.com/working-with-clojure-at-nubank/)
11. [Managing cloud limits (Building Nubank, 2025)](https://building.nu.com/managing-cloud-limits/)
12. [More than 21 thousand databases with a lean team (Building Nubank, 2026)](https://building.nu.com/how-nubank-distributes-infrastructure-ownership-to-operate-more-than-21-thousand-databases-with-a-lean-team/)
13. [10 years of engineering at Nubank (Building Nubank)](https://building.nubank.com/10-years-of-engineering-at-nubank-lessons-from-scaling-to-110-million-customers)
14. [Nubank acquires Cognitect (Building Nubank, 2020)](https://building.nubank.com/nubank-acquires-cognitect-press-release)
15. [Cognitect joins Nubank (Cognitect, 2020)](https://cognitect.com/blog/2020/07/23/Cognitect-Joins-Nubank)
16. [Nubank's story (Datomic)](https://www.datomic.com/nubanks-story.html)
17. [Nubank case study (Cockroach Labs)](https://www.cockroachlabs.com/customers/nubank/)
18. [Nubank and CockroachDB (Cockroach Labs blog)](https://cockroachlabs-www-prod.netlify.app/blog/nubank)
19. [Nubank case study (CNCF)](https://www.cncf.io/case-studies/nubank/)
20. [Nubank's Kubernetes (CNCF case study page)](https://cncf.io/case-study/nubank)
21. [How Kubernetes empowered Nubank engineers to deploy 200 times a week (CNCF, 2020)](https://www.cncf.io/blog/2020/07/10/how-kubernetes-empowered-nubank-engineers-to-deploy-200-times-a-week/)
22. [How Nubank deploys one change per minute (Speaker Deck, 2024)](https://speakerdeck.com/jturolla/scaling-nubank-to-1-deploy-per-minute)
23. [Senior Systems Engineer, Service Provisioning (Nubank job posting)](https://international.nubank.com.br/es/job-page/?id=7658493)
24. [Senior Software Engineer, Colombia (job posting on Built In)](https://builtin.com/job/senior-software-engineer-colombia/3344263)
25. [Scaling with Flutter (Bitrise)](https://bitrise.io/blog/post/scaling-with-flutter-nubank)
26. [Scaling with Flutter (Building Nubank)](https://building.nubank.com/scaling-with-flutter/)
27. [Nubank Flutter showcase](https://flutter.cn/showcase/nubank/)
28. [How Nubank uses Spark to process data (Building Nubank)](https://building.nubank.com/how-nubank-uses-spark-to-process-data/)
29. [A day in the life of an analytics engineer (Building Nubank)](https://building.nubank.com/a-day-in-the-life-of-an-analytics-engineer-at-nubank/)
30. [Data infrastructure and data access in Nubank (SlideShare, 2018)](https://www.slideshare.net/slideshow/ml-meetup-27-data-infrasctructure-and-data-access-in-nubank/129580105)
31. [How Nubank migrated to Databricks SQL (Databricks)](https://www.databricks.com/dataaisummit/session/how-nubank-migrated-databricks-sql-reducing-costs-40-and-doubling)
32. [How Nubank uses Transformers to model financial habits (Building Nubank)](https://building.nubank.com/how-nubank-uses-transformers-to-model-financial-habits-at-scale/)
33. [Foundation models in Nubank's AI platform (Building Nubank)](https://building.nubank.com/foundation-models-ai-nubank-transformation/)
34. [Building customer support AI agents at 100M-user scale (arXiv, 2026)](https://arxiv.org/abs/2606.08867)
35. [Nubank cuts AI agent update cycles (FF News, 2026)](https://ffnews.com/news/nubank-cuts-ai-agent-update-cycles-from-three-weeks-to-under-five-days-by-testin-240a1aeb)
36. [Nubank and OpenAI (OpenAI)](https://openai.com/index/nubank/)
37. [What SPI is (Nubank blog)](https://blog.nubank.com.br/o-que-e-spi-sistema-de-pagamentos-instantaneos/)
38. [Pix: everything you need to know (Nubank blog)](https://blog.nubank.com.br/siglas-do-pix/)
39. [Pix turns 6 (Agência Gov, 2026)](https://agenciagov.ebc.com.br/noticias/202611/pix-celebra-6-anos-como-motor-de-inclusao-e-eficiencia-financeira-em-todo-o-brasil)
40. [Nubank passes Bradesco in customers (Diário do Comércio, 2026)](https://diariodocomercio.com.br/mix/?p=33268)
41. [Architecting Nubank's global financial infrastructure (QCon San Francisco 2026)](https://qconsf.com/presentation/nov2026/architecting-nubanks-global-financial-infrastructure)
