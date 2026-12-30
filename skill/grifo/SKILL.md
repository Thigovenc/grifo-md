---
name: grifo
description: Grifo explora e lê. Modo explorar - investiga um sistema, repositório, site, produto, processo ou assunto e escreve um relatório em Markdown (.md) completo, com fontes, fluxos, partes e perguntas em aberto. Modo ler - transforma um .md em página de leitura com resumo ligado aos trechos, mapa mental, diagrama do sistema, perguntas ao documento, apresentação e comparação entre versões. Use sempre que a pessoa pedir para documentar, explorar, mapear ou explicar algo em markdown, ou enviar um .md longo para ler, visualizar, resumir ou ver como mapa, mesmo sem citar a skill. Exemplos - "documenta esse repositório", "explora esse site e cria um md", "faz um relatório em markdown sobre como funciona X", "abre esse md", "faz um mapa mental disso", "document this codebase". Não use para corrigir o texto de um .md existente nem para converter para Word ou PDF.
---

# Grifo

O Grifo tem dois modos. O pedido da pessoa diz qual usar:

| A pessoa quer | Modo | Leia antes de começar |
|---|---|---|
| Que você investigue algo e escreva um .md: "documenta", "explora", "mapeia", "cria um md sobre", "faz um relatório em markdown" | **Explorar** | `${CLAUDE_SKILL_DIR}/referencias/explorar.md` |
| Ler melhor um .md que ela já tem: "abre esse md", "faz um mapa mental disso", "tá difícil de ler" | **Ler** | `${CLAUDE_SKILL_DIR}/referencias/ler.md` |
| Os dois: "explora X e me mostra no Grifo", "documenta e abre no Grifo" | Explorar, depois Ler | os dois, nessa ordem |

`${CLAUDE_SKILL_DIR}` é a pasta desta skill. Leia só o arquivo do modo que vai usar.

Se a pessoa pedir só para explorar, entregue o .md e termine oferecendo, em uma linha, abrir no Grifo. Não monte a página sem ela pedir: o .md já é a entrega.

Se a pessoa chamar a skill sem dizer o que quer: com um .md anexado, use o modo Ler; sem arquivo, pergunte o que ela quer explorar.
