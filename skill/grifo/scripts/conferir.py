#!/usr/bin/env python3
"""Confere um relatório em Markdown escrito no modo explorar.

    python3 conferir.py relatorio.md

Aponta o que costuma faltar num relatório bem explorado. São avisos para você
avaliar, não regras: corrija o que fizer sentido para o assunto.
"""
import re, sys, unicodedata
from pathlib import Path


def norm(s):
    s = unicodedata.normalize("NFD", s.lower())
    return "".join(c for c in s if unicodedata.category(c) != "Mn")


def ancora(t):
    t = re.sub(r"[`*_~\[\]()]", "", t.strip().lower())
    return re.sub(r"\s", "-", re.sub(r"[^\w\s-]", "", t))


def main():
    if len(sys.argv) != 2:
        sys.exit("Uso: python3 conferir.py relatorio.md")
    p = Path(sys.argv[1])
    texto = p.read_text("utf-8")
    sem_codigo = re.sub(r"^(```|~~~).*?^\1", "", texto, flags=re.S | re.M)
    linhas = sem_codigo.splitlines()
    avisos, erros = [], []

    tits = [(i, len(m.group(1)), m.group(2).strip()) for i, l in enumerate(linhas) if (m := re.match(r"^(#{1,6})\s+(.+?)\s*#*\s*$", l))]
    h1 = [t for t in tits if t[1] == 1]
    if len(h1) != 1:
        erros.append(f"Use exatamente um título `#` (há {len(h1)}). Ele vira o título da página no Grifo.")
    h2 = [t for t in tits if t[1] == 2]
    if len(h2) < 3:
        avisos.append(f"Só {len(h2)} seções `##`. Um relatório explorado costuma ter de 5 a 12.")
    for (i, n, t), (j, m, u) in zip(tits, tits[1:]):
        if m > n + 1:
            avisos.append(f"Pula de nível: \"{t}\" ({'#' * n}) para \"{u}\" ({'#' * m}). No índice e no mapa, isso cria degraus vazios.")
        corpo = "\n".join(linhas[i + 1:j]).strip()
        if not corpo and m <= n:
            avisos.append(f"Seção vazia: \"{t}\".")
    vistos = {}
    for _, n, t in tits:
        vistos.setdefault(norm(t), []).append(t)
    for v in vistos.values():
        if len(v) > 1:
            avisos.append(f"Título repetido: \"{v[0]}\" aparece {len(v)} vezes.")
    for _, n, t in tits:
        if re.fullmatch(r"(?i)(parte|seção|secao|section|part|cap[ií]tulo)\s*\d+", t):
            avisos.append(f"Título genérico: \"{t}\". Diga o assunto da seção.")

    if h1:
        i = h1[0][0]
        prox = next((t[0] for t in tits if t[0] > i), len(linhas))
        abertura = " ".join(l for l in linhas[i + 1:prox] if l.strip() and not l.startswith(("|", "-", "*", ">"))).strip()
        pal = len(abertura.split())
        if pal < 30:
            avisos.append("Falta o resumo no topo: logo abaixo do título, um parágrafo de 3 a 5 frases com o essencial.")
        elif pal > 150:
            avisos.append(f"O resumo do topo tem {pal} palavras. Fique em até 150: o detalhe vem nas seções.")

    nomes = [norm(t) for _, _, t in tits]
    if not any(re.search(r"\b(fontes?|referencias?|sources?|references?|bibliografia)\b", n) for n in nomes):
        erros.append("Falta a seção de fontes (\"Fontes\").")
    else:
        k = next(i for i, n in enumerate(nomes) if re.search(r"\b(fontes?|referencias?|sources?|references?|bibliografia)\b", n))
        ini = tits[k][0]
        fim = tits[k + 1][0] if k + 1 < len(tits) else len(linhas)
        itens = [l for l in linhas[ini + 1:fim] if re.match(r"\s*([-*]|\d+[.)])\s+", l)]
        if len(itens) < 3:
            avisos.append(f"Só {len(itens)} fontes listadas. Confira se cada afirmação importante tem de onde veio.")
    if not any(re.search(r"(perguntas? em aberto|em aberto|lacunas|open questions|unknowns|nao confirmado)", n) for n in nomes):
        avisos.append("Falta \"Perguntas em aberto\": diga o que não deu para descobrir e onde procurar.")

    links = re.findall(r"\]\((https?://[^)\s]+)\)", sem_codigo)
    caminhos = re.findall(r"`([\w./-]+\.\w{1,5}(?::\d+)?)`", sem_codigo)
    if len(links) + len(caminhos) < 3:
        avisos.append("Quase nenhuma fonte junto das afirmações. Coloque link ou caminho de arquivo no fim das frases que precisam.")
    for l in links:
        if re.match(r"https?://(localhost|127\.|0\.0\.0\.0|192\.168\.)", l):
            avisos.append(f"Link local, que ninguém mais abre: {l}")
    ancoras = {ancora(t) for _, _, t in tits}
    for a in re.findall(r"\]\(#([^)\s]+)\)", sem_codigo):
        if a.lower() not in ancoras and not a.startswith("trecho="):
            avisos.append(f"Link para uma seção que não existe: #{a}")

    vagos = re.findall(r"(?i)\b(provavelmente|talvez|acredita-se|parece que|probably|likely|it seems)\b", sem_codigo)
    if len(vagos) > 3:
        avisos.append(f"{len(vagos)} expressões vagas (\"provavelmente\", \"talvez\"...). Troque por fonte, \"(inferido: motivo)\" ou \"(não confirmado)\".")
    if re.search(r"(?i)\(inferido\)", sem_codigo):
        avisos.append("Há \"(inferido)\" sem o motivo. Use \"(inferido: de onde veio a dedução)\".")
    if re.search(r"\b(TODO|TBD|FIXME)\b", sem_codigo) or re.search(r"(?i)(lorem ipsum|a preencher|\[inserir)", sem_codigo):
        erros.append("Ficou texto provisório (TODO, TBD, \"a preencher\").")

    num = sum(1 for l in linhas if re.match(r"\s*\d+[.)]\s+", l))
    blocos = len(re.findall(r"^(```|~~~)\w*", texto, re.M)) // 2
    tabelas = len(re.findall(r"^\|.*\|\s*\n\|\s*:?-{3,}", sem_codigo, re.M))
    palavras = len(re.findall(r"\w+", sem_codigo))

    print(f"{p.name}: {palavras} palavras, {len(tits)} títulos, {num} passos numerados, {tabelas} tabelas, {blocos} blocos de código, {len(links)} links.")
    for e in erros:
        print("ERRO  " + e)
    for a in avisos:
        print("aviso " + a)
    if not erros and not avisos:
        print("Tudo certo.")
    sys.exit(1 if erros else 0)


if __name__ == "__main__":
    main()
