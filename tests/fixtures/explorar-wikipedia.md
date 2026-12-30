# Como funciona a Wikipédia por dentro

A Wikipédia é uma enciclopédia livre, escrita por voluntários e mantida por uma organização sem fins lucrativos, a Wikimedia Foundation. Em dezembro de 2026, ela tinha 364 edições de idioma e cerca de 69 milhões de artigos, com perto de 15 bilhões de visualizações por mês. Por dentro, é um sistema relativamente simples e muito bem guardado em cache: o software MediaWiki, em PHP, com bancos MariaDB, roda em dois data centers nos Estados Unidos, e sete pontos de cache pelo mundo, um deles em São Paulo, entregam a maior parte das páginas sem chegar ao software. O conteúdo segue três regras centrais (ponto de vista neutro, verificabilidade e nada de pesquisa inédita) e é vigiado por patrulheiros humanos e por robôs. O maior desafio atual é a inteligência artificial: as visitas humanas caíram 8% em 2025, enquanto empresas de IA passaram a pagar por acesso em grande volume.

> Explorado em 30/12/2026, com o site wikipedia.org, a Meta-Wiki e a documentação técnica da Wikimedia como fontes primárias e a imprensa para os fatos recentes. Alguns documentos técnicos são de anos anteriores; a data aparece junto de cada um.

## A Wikipédia em números

| Indicador | Valor | Fonte e data |
|---|---|---|
| Edições de idioma | 364 | Meta-Wiki, dez/2026 |
| Artigos em todas as edições | 69.046.474 | Meta-Wiki, dez/2026 |
| Edições com mais de 100 mil artigos | 77 | Meta-Wiki, dez/2026 |
| Visualizações por mês | quase 15 bilhões | Olhar Digital, jan/2026 |
| Editores voluntários | cerca de 250 mil | Exame, jan/2026 |
| Artigos em português | 1.167.488, a 18ª maior edição | Wikipédia (en), mar/2026 |
| Receita da Wikimedia Foundation, ano fiscal 2024-25 | US$ 205,4 milhões | Form 990, mai/2026 |

([Meta-Wiki](https://meta.wikimedia.org/wiki/Wikipedia/la), [Meta-Wiki em português](https://meta.wikimedia.org/wiki/Wikipedia/pt), [Olhar Digital](https://olhardigital.com.br/2026/01/15/internet-e-redes-sociais/wikipedia-comemora-25-anos-com-milhoes-de-artigos-e-curiosidades-dos-bastidores/), [Exame](https://exame.com/tecnologia/da-gambiarra-digital-ao-pilar-da-internet-a-wikipedia-em-25-anos/), [Wikiwand](https://wikwiand-revamp.pages.dev/en/Ptwiki), [Meta-Wiki, Form 990](https://meta.wikimedia.org/wiki/IRS_tax_related_information/2024_Wikimedia_Foundation_Form_990_Frequently_Asked_Questions))

## O que é e para quem

- **Uma enciclopédia que qualquer pessoa pode editar:** começou em inglês em 15 de janeiro de 2001, e a edição em alemão veio em 16 de março do mesmo ano. A edição em português começou em 11 de maio de 2001. ([Meta-Wiki](https://meta.wikimedia.org/wiki/Wikipedia/pt), [Wikipédia](https://www.Wikipedia.com/wiki/Portuguese_Wikipedia))
- **Para leitores:** gratuita, sem anúncios, entre os dez sites mais acessados do mundo. ([Agência Brasil](https://agenciabrasil.ebc.com.br/geral/noticia/2026-01/wikipedia-chega-aos-25-anos-entre-os-10-sites-mais-acessados-do-mundo/), [Brasil de Fato](https://brasildefato.com.br/podcast/brasil-de-fato-entrevista/2026/02/10/ha-25-anos-wikipedia-e-pratica-colaborativa-que-resiste-as-big-techs-mas-pressao-continuara-aponta-especialista/))
- **Para quem reutiliza:** o texto pode ser copiado e adaptado, inclusive para uso comercial, desde que com atribuição e sob a mesma licença. Desde 2023, as novas edições usam a CC BY-SA 4.0, além da GFDL. ([Creative Commons](https://creativecommons.org/2023/06/29/wikipedia-moves-to-cc-4-0-licenses/), [Wikipédia](https://en.wikipedia.com/wiki/Wikipedia:CFAQ))
- **Projetos irmãos:** a mesma fundação mantém Wikidata, Wikimedia Commons e outros. O que não é verbete de enciclopédia (fontes primárias, notícias) vai para esses projetos. ([Simple Wikipedia](https://simple.wikipedia.com/wiki/Wikipedia:5))

## Quem participa

- **Editores voluntários:** escrevem e revisam os artigos, sem pagamento. Na Wikipédia em português, são mais de 8 mil. ([Canaltech](https://canaltech.com.br/internet/wikipedia-completa-25-anos-como-uma-das-maiores-experiencias-comunitarias-da-web/))
- **Administradores:** voluntários com permissões a mais, que podem bloquear contas e apagar páginas. ([Wikibooks](https://en.wikibooks.org/wiki/MediaWiki_Administrator%27s_Handbook/Recent_Changes_Patrol))
- **Patrulheiros e robôs:** revisam as mudanças recentes e desfazem vandalismo. ([Wikipédia](https://www.Wikipedia.org/wiki/Wikipedia:RCP))
- **Wikimedia Foundation:** hospeda os sites, cuida da infraestrutura e do software e arrecada as doações. Não escreve os artigos. (inferido: a fundação é descrita como hospedeira e quem escreve são os voluntários, em [JB](https://www.jb.com.br/ciencia-e-tecnologia/internet/2026/01/1058204-wikipedia-chega-aos-25-anos-entre-os-10-sites-mais-acessados-do-mundo.html))
- **Capítulos locais:** como a Wikimedia Brasil, que organiza oficinas e maratonas de edição. ([Meta-Wiki](https://meta.wikimedia.org/wiki/Wikimedia_Brasil/Report/2025))
- **Doadores:** mais de 18 milhões de doações no ano fiscal 2024-25. ([Meta-Wiki](https://meta.wikimedia.org/wiki/Fundraising/2024-25_Report))
- **Clientes da Wikimedia Enterprise:** empresas que pagam por acesso em grande volume, como Google, Amazon, Meta, Microsoft, Mistral AI e Perplexity. ([TechRepublic](https://www.techrepublic.com/article/news-microsoft-meta-amazon-paying-wikipedia/))

## As regras do conteúdo

- **Cinco pilares:** a Wikipédia é uma enciclopédia; tem ponto de vista neutro; é conteúdo livre que qualquer um pode usar, editar e distribuir; os editores se tratam com respeito; e as regras não são rígidas. ([Rowan University](https://libguides.rowan.edu/using_wikipedia), [Dominican University](https://research.dom.edu/wiki/basics))
- **Ponto de vista neutro:** os artigos não tomam partido. Eles apresentam, de forma justa e proporcional, todas as visões relevantes publicadas por fontes confiáveis. ([Wikipédia](https://de.wikipedia.org/wiki/en:WP:NPOV))
- **Verificabilidade:** tudo precisa poder ser conferido numa fonte confiável e publicada. O que precisa de fonte e não tem pode ser removido. ([Wikipédia](https://www.wikipedia.org/wiki/User:Ocaasi/POL))
- **Nada de pesquisa inédita:** a Wikipédia não publica ideias, dados ou análises próprios dos editores, só o que já foi publicado em outro lugar. ([Wikipédia](https://www.wikipedia.com/wiki/Wikipedia:COPO))
- **Histórico completo:** toda versão anterior de cada página fica salva, então um erro pode ser desfeito a qualquer momento. ([Case Western](https://researchguides.case.edu/wikipedia))
- **Edição só com conta, em português:** a Wikipédia em português não aceita edições de usuários não registrados desde 2020. ([Wikiwand](https://www.wikiwand.com/en/articles/Portuguese_Wikipedia))

## Como uma página chega ao leitor

1. O navegador do leitor pergunta ao DNS da Wikimedia onde fica o site, e o DNS geográfico indica o ponto de cache mais próximo. ([Meta-Wiki](https://meta.wikimedia.org/wiki/Wikimedia_servers/cs))
2. Um balanceador de carga (LVS) recebe o pedido e o entrega a um servidor de cache. ([Wikitech, 2022](https://webcf.waybackmachine.org/web/20220420173649/https://wikitech.wikimedia.org/wiki/Caching_overview))
3. No servidor de cache, o Apache Traffic Server abre a conexão segura e passa o pedido a um cache Varnish em memória, que guarda as páginas por poucos segundos para aguentar picos de acesso. ([Wikitech, 2022](https://webcf.waybackmachine.org/web/20220420173649/https://wikitech.wikimedia.org/wiki/Caching_overview))
4. Se o Varnish não tem a página, ela vai a um segundo cache, em disco, também no Apache Traffic Server, que guarda as páginas por até 24 horas. ([Wikitech, 2022](https://webcf.waybackmachine.org/web/20220420173649/https://wikitech.wikimedia.org/wiki/Caching_overview))
5. Só quando nenhum cache tem a página, o pedido viaja ao data center central, onde o MediaWiki monta o HTML. Para isso, usa o parser cache (texto já convertido, guardado por 22 dias) e, se preciso, o banco MariaDB. ([Wikitech, 2022](https://webcf.waybackmachine.org/web/20220420173649/https://wikitech.wikimedia.org/wiki/Caching_overview), [Meta-Wiki](https://meta.wikimedia.org/wiki/Servers))
6. Imagens e miniaturas vêm por outro caminho, o cluster de cache "upload", que entrega os arquivos guardados no armazenamento Swift. ([Wikitech, 2022](https://webcf.waybackmachine.org/web/20220420173649/https://wikitech.wikimedia.org/wiki/Caching_overview), [Meta-Wiki](https://meta.wikimedia.org/wiki/Wikimedia_servers/tl))

## Como uma edição é publicada e vigiada

1. O editor abre a página, altera o texto e salva. O MediaWiki grava a nova versão no banco MariaDB, sem apagar as anteriores. (inferido: o histórico guarda todas as versões, segundo [Case Western](https://researchguides.case.edu/wikipedia), e o MariaDB guarda os dados estruturados, segundo a [Meta-Wiki](https://meta.wikimedia.org/wiki/Servers))
2. O MediaWiki avisa os caches para descartar a versão antiga da página, e o parser cache deixa de valer porque a revisão mudou. ([Wikitech, 2022](https://webcf.waybackmachine.org/web/20220420173649/https://wikitech.wikimedia.org/wiki/Caching_overview))
3. A edição aparece na página de mudanças recentes, onde patrulheiros voluntários conferem o que entrou. ([Wikipédia](https://en.wikipedia.org/wiki/Vandalism_on_Wikipedia))
4. Na Wikipédia em inglês, o robô ClueBot NG dá a cada edição uma probabilidade de ser vandalismo, com uma rede neural, e desfaz sozinho as que passam do limite. ([Wikipédia](https://EN.wikipedia.com/wiki/User:ClueBot_NG/FAQ))
5. Se a edição for vandalismo, qualquer pessoa pode voltar à versão anterior pelo histórico, e os administradores podem bloquear quem insiste. ([Wikipédia](https://www.wikipedia.com/wiki/Wikipedia:CUV), [Wikibooks](https://en.wikibooks.org/wiki/MediaWiki_Administrator%27s_Handbook/Recent_Changes_Patrol))

## O sistema por dentro

### Software

- **MediaWiki (PHP e JavaScript):** o software da Wikipédia, cerca de 70% em PHP e 30% em JavaScript. ([Meta-Wiki](https://meta.wikimedia.org/wiki/Hardware))
- **MariaDB:** guarda os dados estruturados desde 2013. As wikis são agrupadas em clusters, cada um servido por vários servidores replicados a partir de um servidor principal. ([Meta-Wiki](https://meta.wikimedia.org/wiki/Servers))
- **Memcached:** guarda resultados de consultas e cálculos para não repeti-los. ([Meta-Wiki](https://meta.wikimedia.org/wiki/Hardware))
- **OpenSearch (CirrusSearch):** a busca por texto. ([Meta-Wiki](https://meta.wikimedia.org/wiki/Hardware))
- **Swift:** o armazenamento de arquivos, como imagens. ([Meta-Wiki](https://meta.wikimedia.org/wiki/Wikimedia_servers/tl))

### Entrega

- **gdnsd:** o DNS geográfico, que manda cada leitor para o data center mais próximo. ([Meta-Wiki](https://meta.wikimedia.org/wiki/Wikimedia_servers/cs))
- **LVS e PyBal:** o balanceamento de carga e o monitoramento que tira do ar servidores com problema. ([Meta-Wiki](https://meta.wikimedia.org/wiki/Hardware))
- **Varnish e Apache Traffic Server:** os caches na frente dos servidores de aplicação. ([Meta-Wiki](https://meta.wikimedia.org/wiki/Wikimedia_servers/tl))
- **Debian:** o sistema operacional de todos os servidores. ([Meta-Wiki](https://meta.wikimedia.org/wiki/Wikimedia_servers/tl))
- **Wikimedia Enterprise:** API paga para quem usa o conteúdo em grande volume, com opções de consulta por artigo e de cópia completa. ([PYMNTS](https://www.pymnts.com/news/artificial-intelligence/2026/amazon-meta-microsoft-join-wikimedia-commercial-platform-ai-training/))

### Data centers

| Sigla | Cidade | Função |
|---|---|---|
| eqiad | Ashburn, Virgínia (EUA) | Aplicação e bancos |
| codfw | Carrollton, Texas (EUA) | Aplicação e bancos |
| esams | Amsterdã (Países Baixos) | Cache |
| ulsfo | São Francisco (EUA) | Cache |
| eqsin | Singapura | Cache |
| drmrs | Marselha (França) | Cache |
| magru | São Paulo (Brasil) | Cache |

São sete, três nos Estados Unidos, dois na Europa, um na Ásia e um na América do Sul. ([Meta-Wiki](https://meta.wikimedia.org/wiki/Hardware), [Meta-Wiki](https://meta.wikimedia.org/wiki/Wikimedia_servers/cs))

## Quem paga a conta

- **Receita:** no ano fiscal 2024-25 (julho de 2024 a junho de 2025), a Wikimedia Foundation teve US$ 205,4 milhões de receita. Foram US$ 187,6 milhões em doações e subsídios, US$ 7,2 milhões em investimentos e US$ 10,6 milhões de outras fontes, entre elas a Wikimedia Enterprise. ([Meta-Wiki, Form 990](https://meta.wikimedia.org/wiki/IRS_tax_related_information/2024_Wikimedia_Foundation_Form_990_Frequently_Asked_Questions))
- **Doações:** a campanha de arrecadação somou US$ 184,5 milhões, em mais de 18 milhões de doações, 8% a mais que no ano anterior. ([Meta-Wiki](https://meta.wikimedia.org/wiki/Fundraising/2024-25_Report))
- **Para onde vai:** no plano de 2024-25, a infraestrutura ficava com US$ 92,8 milhões, 49,2% do orçamento. ([Meta-Wiki](https://meta.wikimedia.org/wiki/Wikimedia_Foundation_Annual_Plan/2024-2025/Budget_Details))
- **Fundo de reserva:** a Wikimedia Endowment, separada da fundação, teve US$ 33,1 milhões de receita no mesmo ano, a maior parte de investimentos. ([Meta-Wiki](https://meta.wikimedia.org/wiki/Wikimedia_Endowment_reports/Financial/Audits/2024-2025_-_frequently_asked_questions))

## A Wikipédia e a inteligência artificial

- **Menos visitas humanas:** em 2025, a fundação notou um pico de acessos que pareciam humanos, vindo principalmente do Brasil, e descobriu que eram robôs disfarçados. Depois de corrigir a detecção, as visitas humanas apareceram 8% menores que em 2024. ([Boing Boing](https://boingboing.net/2025/10/17/wikipedia-losing-traffic-to-ai.html), [Computing](https://www.computing.co.uk/news/2025/ai/wikipedia-reports-traffic-drop))
- **O motivo apontado:** buscadores que respondem direto com IA, em vez de mandar o leitor ao site, e o consumo de informação em redes sociais. ([Computing](https://www.computing.co.uk/news/2025/ai/wikipedia-reports-traffic-drop))
- **A resposta:** no aniversário de 25 anos, em janeiro de 2026, a fundação anunciou Amazon, Meta, Microsoft, Mistral AI e Perplexity como clientes da Wikimedia Enterprise, ao lado do Google, cliente desde 2022. ([Constellation Research](https://www.constellationr.com/insights/news/wikimedia-enterprise-adds-more-llm-providers), [DeepLearning.AI](https://www.deeplearning.ai/the-batch/wikimedia-foundation-strikes-deals-with-amazon-meta-microsoft-mistral-ai-and-perplexity))
- **O que se compra:** acesso rápido e em volume, não exclusividade. O conteúdo continua livre para todos. ([TechBloat](https://www.techbloat.com/?p=1902914))
- **O que falta:** em outubro de 2026, a diretora-executiva, Bernadette Meehan, disse que OpenAI e Anthropic não estão entre os clientes divulgados. ([Axios](https://www.axios.com/2026/10/02/wikipedia-ceo-ai-traffic-loss))

## Riscos

- **Dependência de doações:** quase toda a receita vem de doações, e menos visitas humanas significam menos gente vendo os pedidos de doação. (inferido: as doações são a maior parte da receita e as visitas caíram, conforme as seções acima)
- **Robôs e raspadores:** robôs que imitam pessoas sobrecarregam a infraestrutura e distorcem as estatísticas. ([Computing](https://www.computing.co.uk/news/2025/ai/wikipedia-reports-traffic-drop))
- **Poucos voluntários por idioma:** cerca de 250 mil editores no mundo e pouco mais de 8 mil em português cuidam de dezenas de milhões de artigos. ([Exame](https://exame.com/tecnologia/da-gambiarra-digital-ao-pilar-da-internet-a-wikipedia-em-25-anos/), [Canaltech](https://canaltech.com.br/internet/wikipedia-completa-25-anos-como-uma-das-maiores-experiencias-comunitarias-da-web/))
- **Pressão política e desinformação:** a enciclopédia virou alvo prioritário de quem contesta a ciência e a história, segundo especialista ouvido pelo Brasil de Fato. ([Brasil de Fato](https://brasildefato.com.br/podcast/brasil-de-fato-entrevista/2026/02/10/ha-25-anos-wikipedia-e-pratica-colaborativa-que-resiste-as-big-techs-mas-pressao-continuara-aponta-especialista/))

## Perguntas em aberto

- Quais são os números do ano fiscal 2025-26, encerrado em junho de 2026? A auditoria já foi publicada, mas não foi possível abri-la. Ver os relatórios financeiros na Meta-Wiki.
- A arquitetura de cache ainda é a descrita em 2022? A página do Wikitech com o desenho atual não abriu. Ver a página "Caching overview" no Wikitech.
- Quanto a Wikimedia Enterprise fatura hoje? Os valores dos contratos não são divulgados nas fontes lidas.
- Quantos editores ativos a Wikipédia em português tem por mês, com o critério oficial (5 ou mais edições)? O último número encontrado é de 2016. Ver Special:Statistics em pt.wikipedia.org.
- Qual é a participação do ponto de cache de São Paulo no tráfego brasileiro? Não aparece nas fontes lidas.

## Glossário

- **MediaWiki:** o software livre que roda a Wikipédia e milhares de outras wikis.
- **Cache:** cópia guardada de uma página para entregá-la rápido, sem montar de novo.
- **Parser cache:** cópia do texto do artigo já convertido em HTML.
- **Patrulha de mudanças recentes:** voluntários que conferem as edições assim que entram.
- **Wikimedia Enterprise:** serviço pago de acesso em grande volume ao conteúdo.
- **CC BY-SA:** licença que permite copiar e adaptar com atribuição e mantendo a mesma licença.

## Fontes

Todas consultadas em 30/12/2026.

1. Meta-Wiki, [Wikipedia (número de idiomas e artigos)](https://meta.wikimedia.org/wiki/Wikipedia/la), dez/2026, e [versão em português](https://meta.wikimedia.org/wiki/Wikipedia/pt), nov/2026.
2. Meta-Wiki, [Wikimedia servers (hardware e software)](https://meta.wikimedia.org/wiki/Hardware), [Servers](https://meta.wikimedia.org/wiki/Servers) e [versões traduzidas](https://meta.wikimedia.org/wiki/Wikimedia_servers/cs).
3. Wikitech, [Caching overview](https://webcf.waybackmachine.org/web/20220420173649/https://wikitech.wikimedia.org/wiki/Caching_overview), cópia arquivada de abr/2022.
4. Meta-Wiki, [Form 990 do ano fiscal 2024-25](https://meta.wikimedia.org/wiki/IRS_tax_related_information/2024_Wikimedia_Foundation_Form_990_Frequently_Asked_Questions), [relatório de arrecadação 2024-25](https://meta.wikimedia.org/wiki/Fundraising/2024-25_Report) e [orçamento 2024-25](https://meta.wikimedia.org/wiki/Wikimedia_Foundation_Annual_Plan/2024-2025/Budget_Details).
5. Wikipédia, [políticas de conteúdo](https://www.wikipedia.com/wiki/Wikipedia:COPO), [ponto de vista neutro](https://de.wikipedia.org/wiki/en:WP:NPOV) e [licença](https://en.wikipedia.com/wiki/Wikipedia:CFAQ).
6. Wikipédia, [vandalismo](https://en.wikipedia.org/wiki/Vandalism_on_Wikipedia) e [ClueBot NG](https://EN.wikipedia.com/wiki/User:ClueBot_NG/FAQ).
7. Creative Commons, [Wikipedia moves to CC 4.0](https://creativecommons.org/2023/06/29/wikipedia-moves-to-cc-4-0-licenses/), jun/2023.
8. Queda de visitas e IA: [Computing](https://www.computing.co.uk/news/2025/ai/wikipedia-reports-traffic-drop), out/2025, e [Axios](https://www.axios.com/2026/10/02/wikipedia-ceo-ai-traffic-loss), out/2026.
9. Wikimedia Enterprise: [TechRepublic](https://www.techrepublic.com/article/news-microsoft-meta-amazon-paying-wikipedia/) e [Constellation Research](https://www.constellationr.com/insights/news/wikimedia-enterprise-adds-more-llm-providers), jan/2026.
10. 25 anos: [Agência Brasil](https://agenciabrasil.ebc.com.br/geral/noticia/2026-01/wikipedia-chega-aos-25-anos-entre-os-10-sites-mais-acessados-do-mundo/), [Olhar Digital](https://olhardigital.com.br/2026/01/15/internet-e-redes-sociais/wikipedia-comemora-25-anos-com-milhoes-de-artigos-e-curiosidades-dos-bastidores/), [Canaltech](https://canaltech.com.br/internet/wikipedia-completa-25-anos-como-uma-das-maiores-experiencias-comunitarias-da-web/) e [Exame](https://exame.com/tecnologia/da-gambiarra-digital-ao-pilar-da-internet-a-wikipedia-em-25-anos/), jan/2026.
