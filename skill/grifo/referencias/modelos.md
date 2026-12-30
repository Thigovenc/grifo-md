# Modelos por tipo de assunto

Cada modelo traz as perguntas-base e um esboço. Use como ponto de partida: tire o que não se aplica, junte seções pequenas e acrescente o que o assunto pede. Se o assunto misturar tipos (por exemplo, um produto com o seu sistema por trás), combine os modelos.

## Sistema de software ou repositório

Perguntas-base: o que o sistema faz e para quem? Quais partes rodam (serviços, apps, workers, jobs) e onde? Como as partes se falam? Onde ficam os dados e qual é o modelo? Quais são os fluxos principais, do pedido à resposta? O que depende de fora (APIs, nuvem, filas)? Como se roda localmente e como vai para produção? Quais decisões explicam o desenho? O que está mudando agora? Onde estão os riscos e a dívida técnica?

```markdown
# <Nome do sistema>

<Resumo: o que é, como funciona no essencial e o que mais importa saber.>

## Contexto
- **Para quem:** ...
- **O que resolve:** ...
- **Fora do escopo:** ...

## Visão geral
<Parágrafo curto e, se ajudar, um diagrama Mermaid das partes.>

## Componentes
### <Grupo, por exemplo Backend>
- **<Componente> (<tecnologia>):** o que faz. (`caminho/do/arquivo`)

## Fluxos
### <Nome do fluxo, por exemplo Criar um pedido>
1. <Quem> <faz o quê> <para quem>. (`arquivo:linha`)

## Dados
<Tabelas principais, com o SQL ou o schema real em bloco de código.>

## Integrações externas
| Serviço | Para quê | Como (protocolo) |

## Como rodar e publicar
<Comandos reais, variáveis de ambiente necessárias (só os nomes), CI.>

## Decisões de arquitetura
| Decisão | Motivo | Contrapartida |

## O que está mudando
<Do histórico do git: áreas mais alteradas, migrações em andamento.>

## Riscos e dívida técnica

## Perguntas em aberto

## Glossário

## Fontes
```

## Site, produto ou serviço

Perguntas-base: o que é, para quem e qual problema resolve? Quais são as principais funções e como se usa? Quanto custa e como cobra? Como se compara às alternativas? Quem está por trás (empresa, tamanho, histórico)? Quais limites, termos e políticas importam (dados, cancelamento)? O que mudou recentemente? Como funciona por dentro, se houver informação pública?

Esboço: Resumo · O que é e para quem · Principais funções · Como se usa (fluxo típico em lista numerada) · Planos e preços (tabela com data) · Alternativas (tabela comparativa) · Empresa e histórico · Termos, dados e privacidade · Novidades recentes · Como funciona por dentro (se houver) · Pontos fortes e fracos · Perguntas em aberto · Fontes.

## Processo, operação ou organização

Perguntas-base: qual é o objetivo do processo e onde começa e termina? Quem participa e qual é o papel de cada um? Quais são as etapas, as decisões e as exceções? Quais documentos, sistemas e prazos entram? Quais regras ou leis valem? Quanto custa e quanto demora? Onde costuma dar errado?

Esboço: Resumo · Objetivo e limites · Participantes (lista com **Nome:** papel) · Etapas (lista numerada por fase) · Exceções e casos especiais · Documentos e sistemas · Regras e prazos (tabela) · Custos e tempos · Problemas comuns e como evitar · Perguntas em aberto · Fontes.

## Assunto, tema ou campo de estudo

Perguntas-base: qual é a definição em poucas palavras? De onde vem (história curta)? Quais são as ideias centrais e como se ligam? Como funciona na prática, com um exemplo? Quais números e fatos importam? Onde especialistas discordam? Quais são os equívocos comuns? Por onde continuar estudando?

Esboço: Resumo · Definição · Contexto e história · Conceitos centrais (uma subseção por conceito) · Como funciona na prática (exemplo passo a passo) · Números que importam (tabela com fonte e data) · Debates e divergências (cada lado com o seu melhor argumento) · Equívocos comuns · Para se aprofundar · Glossário · Perguntas em aberto · Fontes.

## Comparação ou análise de mercado

Perguntas-base: o que exatamente se compara e por quais critérios? Quais são as opções relevantes hoje? Como cada uma se sai em cada critério, com fonte? Para que perfil cada opção é melhor? O que muda rápido e precisa ser reconferido?

Esboço: Resumo com a recomendação ou o quadro geral · Critérios e por que importam · Opções (uma subseção por opção, com **Ponto forte:** e **Ponto fraco:**) · Tabela comparativa · Qual escolher em cada caso · O que conferir antes de decidir · Perguntas em aberto · Fontes.
