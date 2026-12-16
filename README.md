# Grifo

Leia, entenda e marque arquivos Markdown gigantes.

Hoje muita coisa chega em `.md`: respostas de IA, planos, documentação. O Grifo transforma esse arquivo em uma página boa de ler, com índice, busca, mapa mental e exportação.

![Tela de leitura do Grifo, com capa amarela, índice colorido e resumo](docs/imagens/leitura.png)

## O que ele faz

- **Leitura limpa:** capa, índice, busca, seções que recolhem e uma cor para cada seção.
- **Mapa mental:** montado a partir dos títulos e das listas, com busca e foco em um ramo.
- **Marcações:** selecione um trecho para marcar, anotar ou copiar.
- **Copiar fácil:** botão próprio em cada seção, tabela e bloco de código, com a formatação.
- **Exportar:** PDF, Word, HTML ou Markdown, com resumo, marcações e mapa se você quiser.
- **Com o Claude:** resumo com link para os trechos originais, explicação de trechos difíceis e mapa por tema.

![Mapa mental de um documento, com um ramo de cada cor](docs/imagens/mapa.png)

## Como usar

### No navegador

Baixe [`docs/index.html`](docs/index.html) e abra com dois cliques. Depois clique em **Abrir .md**, arraste o arquivo para a página ou cole o texto.

É preciso internet para carregar as bibliotecas. O conteúdo dos seus arquivos não sai do navegador.

### Como skill do Claude

```bash
./ferramentas/empacotar_skill.sh
```

Isso gera o `grifo.skill`. Adicione esse arquivo às suas skills no Claude, mande um `.md` e diga algo como "abre esse md" ou "faz um mapa mental disso".

### Pela linha de comando

Gera uma página com o documento já dentro. Só precisa de Python 3.

```bash
python3 skill/grifo/scripts/montar.py documento.md -o pagina.html
```

Com `--resumo` e `--mapa` você inclui um resumo e um mapa escritos em Markdown. O script confere se cada trecho citado no resumo existe no documento e para se algum não existir.

## Onde cada função está disponível

| Função | No navegador | Publicado no Claude |
|---|---|---|
| Leitura, mapa, marcações e exportação | Sim | Sim |
| Resumir, explicar e montar mapa com o Claude | Não | Sim |

No Claude, essas funções só rodam quando a pessoa clica, e o uso conta na conta dela.

## Limites conhecidos

- Documentos, marcações e edições ficam salvos só naquele navegador.
- No PDF, emojis saem em preto e branco, e letras como as do japonês, chinês e árabe viram "?". No Word e no HTML elas são mantidas.
- Imagens que vêm de sites aparecem como link.

## Estrutura

```
skill/grifo/
  SKILL.md                  instruções para o Claude
  assets/leitor.html        o leitor: interface, mapa e exportação
  assets/fontes-pdf.json    fontes usadas no PDF
  scripts/montar.py         junta o leitor com os documentos
docs/index.html             versão pronta, gerada por ferramentas/montar_site.sh
exemplos/                   documentos de exemplo
ferramentas/                scripts de montagem
testes/testar.py            testes em navegador
```

Edite sempre `skill/grifo/assets/leitor.html`. O `docs/index.html` é gerado a partir dele.

## Testes

```bash
npm install
pip install playwright && playwright install chromium
python3 testes/testar.py
```

## Licenças de terceiros

Veja [`LICENCAS-DE-TERCEIROS.md`](LICENCAS-DE-TERCEIROS.md).
