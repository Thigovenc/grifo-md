#!/usr/bin/env python3
"""Check a Markdown report written in explore mode.

    python3 check.py report.md

Points out what a well-explored report usually has and this one lacks. These are
warnings for you to judge, not rules: fix what makes sense for the subject.
Reports in English and Portuguese are both understood.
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
        sys.exit("Usage: python3 check.py report.md")
    p = Path(sys.argv[1])
    texto = p.read_text("utf-8")
    # code blocks become a marker line, so a section with only code is not "empty"
    sem_codigo = re.sub(r"^(```|~~~).*?^\1\w*$", "[code]", texto, flags=re.S | re.M)
    linhas = sem_codigo.splitlines()
    avisos, erros = [], []

    tits = [(i, len(m.group(1)), m.group(2).strip()) for i, l in enumerate(linhas) if (m := re.match(r"^(#{1,6})\s+(.+?)\s*#*\s*$", l))]
    h1 = [t for t in tits if t[1] == 1]
    if len(h1) != 1:
        erros.append(f"Use exactly one `#` heading (found {len(h1)}). It becomes the page title in Grifo.")
    h2 = [t for t in tits if t[1] == 2]
    if len(h2) < 3:
        avisos.append(f"Only {len(h2)} `##` sections. An explored report usually has 5 to 12.")
    for (i, n, t), (j, m, u) in zip(tits, tits[1:]):
        if m > n + 1:
            avisos.append(f"Skips a level: \"{t}\" ({'#' * n}) to \"{u}\" ({'#' * m}). In the outline and the map this leaves empty steps.")
        corpo = "\n".join(linhas[i + 1:j]).strip()
        if not corpo and m <= n:
            avisos.append(f"Empty section: \"{t}\".")
    vistos = {}
    for _, n, t in tits:
        vistos.setdefault(norm(t), []).append(t)
    for v in vistos.values():
        if len(v) > 1:
            avisos.append(f"Repeated heading: \"{v[0]}\" appears {len(v)} times.")
    for _, n, t in tits:
        if re.fullmatch(r"(?i)(parte|seção|secao|section|part|chapter|cap[ií]tulo)\s*\d+", t):
            avisos.append(f"Generic heading: \"{t}\". Say what the section is about.")

    if h1:
        i = h1[0][0]
        prox = next((t[0] for t in tits if t[0] > i), len(linhas))
        abertura = " ".join(l for l in linhas[i + 1:prox] if l.strip() and not l.startswith(("|", "-", "*", ">"))).strip()
        pal = len(abertura.split())
        if pal < 30:
            avisos.append("Missing summary at the top: right under the title, a paragraph of 3 to 5 sentences with the essentials.")
        elif pal > 150:
            avisos.append(f"The top summary has {pal} words. Keep it to 150: details go in the sections.")

    nomes = [norm(t) for _, _, t in tits]
    if not any(re.search(r"\b(fontes?|referencias?|sources?|references?|bibliografia)\b", n) for n in nomes):
        erros.append("Missing the sources section (\"Sources\").")
    else:
        k = next(i for i, n in enumerate(nomes) if re.search(r"\b(fontes?|referencias?|sources?|references?|bibliografia)\b", n))
        ini = tits[k][0]
        fim = tits[k + 1][0] if k + 1 < len(tits) else len(linhas)
        itens = [l for l in linhas[ini + 1:fim] if re.match(r"\s*([-*]|\d+[.)])\s+", l)]
        if len(itens) < 3:
            avisos.append(f"Only {len(itens)} sources listed. Check that every important claim says where it came from.")
    if not any(re.search(r"(perguntas? em aberto|em aberto|lacunas|open questions|unknowns|unanswered|gaps|nao confirmado)", n) for n in nomes):
        avisos.append("Missing \"Open questions\": say what you could not find out and where to look.")

    links = re.findall(r"\]\((https?://[^)\s]+)\)", sem_codigo)
    caminhos = re.findall(r"`([\w./-]+\.\w{1,5}(?::\d+)?)`", sem_codigo)
    if len(links) + len(caminhos) < 3:
        avisos.append("Almost no sources next to the claims. Put a link or file path at the end of the sentences that need one.")
    for l in links:
        if re.match(r"https?://(localhost|127\.|0\.0\.0\.0|192\.168\.)", l):
            avisos.append(f"Local link that nobody else can open: {l}")
    ancoras = {ancora(t) for _, _, t in tits}
    for a in re.findall(r"\]\(#([^)\s]+)\)", sem_codigo):
        if a.lower() not in ancoras and not a.startswith("trecho="):
            avisos.append(f"Link to a section that does not exist: #{a}")

    vagos = re.findall(r"(?i)\b(provavelmente|talvez|acredita-se|parece que|probably|perhaps|maybe|it seems|is believed)\b", sem_codigo)
    if len(vagos) > 3:
        avisos.append(f"{len(vagos)} vague words (\"probably\", \"maybe\"...). Replace them with a source, \"(inferred: reason)\" or \"(unconfirmed)\".")
    if re.search(r"(?i)\((inferido|inferred)\)", sem_codigo):
        avisos.append("There is an \"(inferred)\" without its reason. Write \"(inferred: where the deduction came from)\".")
    if re.search(r"\b(TODO|TBD|FIXME)\b", sem_codigo) or re.search(r"(?i)(lorem ipsum|a preencher|to be filled|\[inserir|\[insert)", sem_codigo):
        erros.append("Placeholder text left in (TODO, TBD, \"to be filled\").")

    num = sum(1 for l in linhas if re.match(r"\s*\d+[.)]\s+", l))
    blocos = len(re.findall(r"^(```|~~~)\w*", texto, re.M)) // 2
    tabelas = len(re.findall(r"^\|.*\|\s*\n\|\s*:?-{3,}", sem_codigo, re.M))
    palavras = len(re.findall(r"\w+", sem_codigo))

    print(f"{p.name}: {palavras} words, {len(tits)} headings, {num} numbered steps, {tabelas} tables, {blocos} code blocks, {len(links)} links.")
    for e in erros:
        print("ERROR   " + e)
    for a in avisos:
        print("warning " + a)
    if not erros and not avisos:
        print("All good.")
    sys.exit(1 if erros else 0)


if __name__ == "__main__":
    main()
