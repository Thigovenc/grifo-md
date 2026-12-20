# Como funciona o Spotify por dentro

Este documento reúne o que o próprio Spotify e seus parceiros já publicaram sobre a arquitetura do serviço: como a música chega ao celular, como cada clique vira dado e como esses dados viram o Discover Weekly e o Wrapped. É uma visão simplificada, montada a partir de posts e palestras públicas de 2013 a 2023. Detalhes internos não são públicos, e o estado atual pode ser diferente.

## Resumo

- O backend é feito de **milhares de microsserviços**, em geral em Java, que conversam por gRPC.
- Tudo roda no **Google Cloud** desde a migração de 2016 a 2018. Antes, o Spotify tinha data centers próprios.
- O áudio não sai do backend: os arquivos ficam em **CDNs** e o app baixa pedaços deles direto da borda.
- Cada ação do usuário vira um **evento**. São mais de 100 bilhões por dia, levados pelo Cloud Pub/Sub até o Cloud Storage e o BigQuery.
- Pipelines em **Scio** no Dataflow transformam esses eventos em recomendações, relatórios e no Wrapped.

## Escala

| Métrica | Valor | Fonte e ano |
|---|---|---|
| Microsserviços no backend | mais de mil | Engenharia do Spotify, 2018 |
| Serviços em produção no Kubernetes | mais de 1.600 | Altoros, 2021 |
| Clusters Kubernetes | mais de 150 | CNCF, 2021 |
| Eventos gerados por dia | mais de 100 bilhões | Engenharia do Spotify, 2017 |
| Deploys em produção por dia | cerca de 3.000 | DockerCon, 2023 |
| Faixas no catálogo | mais de 50 milhões | Engenharia do Spotify, 2020 |

## Visão geral

O sistema se divide em três caminhos que quase não se misturam:

1. **Caminho do controle:** login, busca, playlists e "o que tocar agora". Passa pelos microsserviços.
2. **Caminho do áudio:** o arquivo da música. Sai das CDNs, sem passar pelo backend.
3. **Caminho dos dados:** tudo o que o usuário faz vira evento, e os eventos alimentam os pipelines de dados.

```mermaid
flowchart LR
  App[App do Spotify] -->|gRPC| Backend[Microsserviços]
  App -->|HTTPS, pedaços do arquivo| CDN[CDN de áudio]
  App -->|eventos| PubSub[Cloud Pub/Sub]
  PubSub --> Dados[Pipelines de dados]
  Dados --> Backend
```

## Componentes

### Apps

- **Apps do Spotify:** celular, desktop, web, TV e carro. Falam com o backend para controle e baixam o áudio direto das CDNs.

### Backend de serviços

- **Microsserviços:** o backend processa milhões de requisições por segundo, distribuídas por mais de mil microsserviços, cada um mantido por um squad.
- **Apollo:** framework próprio em Java para escrever serviços. A maior parte do backend usa Apollo.
- **gRPC e Envoy:** o Spotify trocou seu protocolo próprio de mensagens, o Hermes, por gRPC, e passou a usar o Envoy no lugar de soluções caseiras.
- **Serviço de contas:** guarda usuários e assinaturas. A troca de Postgres para Cassandra foi feita com o sistema no ar, com as chamadas ao banco de usuários encapsuladas em um serviço REST.
- **Serviço de playlists:** guarda as playlists de cada usuário. O Cassandra foi escolhido em parte pela flexibilidade para playlists.
- **Serviço de personalização (UPS):** guarda o perfil de gosto de cada usuário e é central para o sistema de personalização. Roda sobre Cassandra.
- **Padlock:** serviço de gestão de chaves que guarda os chaveiros de todos os usuários e ajuda os squads a criptografar dados pessoais.

### Armazenamento

- **Cassandra:** o Spotify chegou a rodar mais de 100 clusters de Cassandra em produção.
- **Bigtable:** banco gerenciado do Google, usado por serviços e como armazenamento intermediário entre jobs do Dataflow.
- **Cloud Storage:** guarda os eventos em lotes por hora, além de arquivos e imagens.
- **BigQuery:** onde analistas e cientistas de dados consultam os eventos.

### Entrega de áudio

- **Arquivos de áudio:** cada faixa é um arquivo codificado e criptografado. O app pede o arquivo em pedaços, por requisições HTTP de intervalo de bytes, e controla o próprio buffer.
- **CDN de áudio:** a entrega de áudio usa várias CDNs ao mesmo tempo, com Akamai e AWS para o conteúdo crítico. O Fastly também entrega áudio há anos.
- **CDN de outros conteúdos:** imagens, atualizações do app e outros arquivos foram padronizados no Fastly.

### Entrega de eventos

- **Cloud Pub/Sub:** todos os eventos são publicados no Cloud Pub/Sub, com um tópico dedicado para cada tipo de evento. Ele substituiu o Kafka em 2016.
- **ETL de eventos:** consome os eventos, agrupa em lotes por hora, remove duplicados e entrega no Cloud Storage.

### Dados e recomendação

- **Scio no Dataflow:** a maior parte dos pipelines de dados é escrita em Scio, uma API em Scala para o Apache Beam, e roda no Google Cloud Dataflow.
- **Recomendações:** Discover Weekly, Release Radar e outras playlists personalizadas saem desses pipelines.
- **Wrapped:** a retrospectiva anual roda como um dos maiores jobs do Dataflow já executados, com o Bigtable como armazenamento intermediário entre jobs.

### Plataforma

- **Kubernetes no GKE:** cerca de 40 clusters multi-tenant no GKE rodam os serviços de backend e web. Alguns serviços ainda rodam no Helios, o orquestrador antigo.
- **Backstage:** portal interno que reúne serviços, pipelines, documentação e ferramentas. Foi aberto como código livre em 2020.

## Fluxo: apertar play

1. O app pede ao backend os dados da faixa: metadados, permissões e onde está o arquivo.
2. O app baixa os primeiros pedaços do arquivo direto da CDN mais próxima.
3. Enquanto toca, o app vai buscando os próximos pedaços e já começa a carregar a faixa seguinte.
4. A chave para descriptografar o áudio vem por um fluxo autenticado com o backend.
5. Cada play, pausa e pulo vira um evento enviado para o Cloud Pub/Sub.

```text
App ──► Backend (metadados, permissão, chave)
App ──► CDN mais próxima (pedaços do arquivo, ~512 kB cada)
App ──► Pub/Sub (evento: play, pause, skip)
```

## Fluxo: do clique à recomendação

1. O evento chega ao tópico do seu tipo no Cloud Pub/Sub.
2. O ETL agrupa os eventos por hora, tira duplicados e grava no Cloud Storage.
3. Pipelines em Scio leem esses lotes e calculam gostos, contagens e recomendações.
4. Os resultados vão para Bigtable e BigQuery.
5. Serviços como o de personalização leem esses resultados e devolvem ao app a playlist da semana.

```scala
// Exemplo ilustrativo de pipeline em Scio: conta plays por faixa em um dia
val sc = ScioContext()
sc.avroFile[PlayEvent]("gs://eventos/play/2023-11-01/*.avro")
  .map(e => (e.trackId, 1L))
  .sumByKey
  .saveAsTextFile("gs://agregados/plays-por-faixa/2023-11-01")
sc.run()
```

## Linha do tempo

| Ano | Mudança |
|---|---|
| 2014 | Microsserviços em contêineres, orquestrados pelo Helios. Fim do P2P na entrega de áudio |
| 2015 | Criação do Scio. Troca do banco de usuários de Postgres para Cassandra |
| 2016 | Anúncio da migração para o Google Cloud. Eventos passam do Kafka para o Cloud Pub/Sub |
| 2016 a 2018 | Cerca de 1.200 serviços e 20 mil jobs de dados migrados |
| 2018 | Início da migração do Helios para o Kubernetes |
| 2019 | Wrapped roda como o maior conjunto de jobs do Dataflow em uma campanha |
| 2020 | Backstage vira código aberto. CDNs de conteúdo padronizadas no Fastly |

## Decisões de arquitetura

| Decisão | Motivo | Contrapartida |
|---|---|---|
| Comprar nuvem em vez de manter data centers | Times focados em produto, não em infraestrutura | Dependência de um único provedor |
| Pub/Sub no lugar do Kafka | Operar o Kafka em escala era difícil | Menos controle sobre a fila |
| Áudio direto das CDNs | Baixa latência e menos carga no backend | Custo e configuração de várias CDNs |
| Kubernetes no lugar do Helios | Ecossistema maior que a ferramenta própria | Migração longa, com os dois rodando juntos |
| gRPC no lugar do Hermes | Padrão aberto, com ferramentas prontas | Migrar mais de mil serviços |

## Riscos e perguntas em aberto

- **Muitos serviços:** com mais de mil microsserviços, saber quem é dono de quê depende do Backstage estar sempre atualizado.
- **Dados pessoais espalhados:** apagar um usuário chamando cada serviço não escala. Por isso o Spotify criptografa dados pessoais com chaves por usuário.
- **Migrações longas:** parte dos serviços ainda rodava no Helios em 2023.
- **Pergunta em aberto:** os posts públicos não explicam como funciona a busca nem como o catálogo de metadados é guardado hoje.

## Fontes

- [Spotify's Event Delivery: The Road to the Cloud](https://engineering.atspotify.com/2016/3/spotifys-event-delivery-the-road-to-the-cloud-part-iii), Engenharia do Spotify, 2016
- [Reliable export of Cloud Pub/Sub streams to Cloud Storage](https://engineering.atspotify.com/2017/4/reliable-export-of-cloud-pubsub-streams-to-cloud-storage), Engenharia do Spotify, 2017
- [Personalization at Spotify using Cassandra](https://engineering.atspotify.com/2015/1/personalization-at-spotify-using-cassandra), Engenharia do Spotify, 2015
- [Switching user database on a running system](https://engineering.atspotify.com/2015/6/user-database-switch), Engenharia do Spotify, 2015
- [Scalable User Privacy](https://engineering.atspotify.com/2018/9/scalable-user-privacy), Engenharia do Spotify, 2018
- [How Spotify Aligned CDN Services](https://engineering.atspotify.com/2020/2/how-spotify-aligned-cdn-services-for-a-lightning-fast-streaming-experience), Engenharia do Spotify, 2020
- [How Spotify Optimized the Largest Dataflow Job Ever for Wrapped 2020](https://engineering.atspotify.com/2021/2/how-spotify-optimized-the-largest-dataflow-job-ever-for-wrapped-2020), Engenharia do Spotify, 2021
- [Spotify case study](https://kubernetes.io/case-studies/spotify/), Kubernetes e CNCF
- [Demystifying Kubernetes Platforms with Backstage](https://www.infoq.com/presentations/kubernetes-backstage), InfoQ, 2023
