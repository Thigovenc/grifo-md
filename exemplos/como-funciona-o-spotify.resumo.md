Um retrato da arquitetura do Spotify montado só com material público de 2013 a 2023. A ideia central: controle, áudio e dados seguem caminhos separados, e é isso que deixa o serviço rápido e escalável.

- O backend tem mais de mil microsserviços em Java que conversam por gRPC, rodando no Kubernetes do Google Cloud. [ver no texto](<#trecho=distribuídas por mais de mil microsserviços, cada um mantido por um squad>)
- O áudio nunca passa pelo backend: o app baixa pedaços do arquivo direto de CDNs como Akamai, AWS e Fastly. [ver no texto](<#trecho=O app pede o arquivo em pedaços, por requisições HTTP de intervalo de bytes>)
- Cada play, pausa e pulo vira evento, mais de 100 bilhões por dia, levados pelo Pub/Sub até o Cloud Storage. [ver no texto](<#trecho=com um tópico dedicado para cada tipo de evento>)
- Recomendações e Wrapped saem de pipelines em Scio no Dataflow, com o Bigtable entre os jobs. [ver no texto](<#trecho=um dos maiores jobs do Dataflow já executados>)
- O maior risco é a escala organizacional: saber quem é dono de cada serviço depende do Backstage estar atualizado. [ver no texto](<#trecho=saber quem é dono de quê depende do Backstage estar sempre atualizado>)
- O documento não explica como funcionam a busca e o catálogo de metadados, porque os posts públicos não cobrem isso.
