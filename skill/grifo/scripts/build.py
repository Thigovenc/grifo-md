#!/usr/bin/env python3
"""Build the Grifo reader page with one or more .md files inside.

Usage:
  python3 build.py file.md [other.md ...] -o grifo.html
      [--title "Page name"] [--lang auto|en|pt] [--summary summary.md] [--map map.md]
      [--architecture architecture.json]

--summary, --map and --architecture apply to the first file. For the others, repeat the option
with the file name in front: --summary other.md=summary2.md
"""
import argparse, base64, gzip, hashlib, html, json, re, sys
from pathlib import Path
from urllib.parse import quote, unquote


def ler(p):
    p = Path(p)
    if not p.is_file():
        sys.exit(f"File not found: {p}")
    b = p.read_bytes()
    for enc in ("utf-8-sig", "utf-16" if b[:2] in (b"\xff\xfe", b"\xfe\xff") else "utf-8", "cp1252"):
        try:
            return b.decode(enc).replace("\r\n", "\n")
        except UnicodeDecodeError:
            pass
    return b.decode("utf-8", "replace")


def por_doc(opcoes, arquivos, rotulo):
    nomes, out = [Path(a).name for a in arquivos], {}
    for o in opcoes:
        alvo, sep, caminho = o.partition("=")
        if not sep:
            alvo, caminho = nomes[0], o
        if alvo not in nomes:
            sys.exit(f"--{rotulo}: '{alvo}' is not one of the files given ({', '.join(nomes)})")
        out[alvo] = ler(caminho)
    return out


def simples(t):
    """Text as shown on the page: no Markdown marks, no spaces, lower case."""
    t = re.sub(r"!?\[([^\]]*)\]\([^)]*\)", r"\1", t)
    t = re.sub(r"^\s*(?:#{1,6}|>+|[-*+]|\d+[.)])\s+(?:\[[ xX]\]\s+)?", "", t, flags=re.M)
    t = re.sub(r"[*_`~|\\]", " ", html.unescape(t))
    return re.sub(r"\s+", "", t).lower()


def ligar(resumo, src, nome):
    """Check that every quoted passage exists in the document and prepare the link."""
    base, faltam, n = simples(src), [], 0

    def troca(m):
        nonlocal n
        n += 1
        q = unquote(m[1]) if re.search(r"%[0-9A-Fa-f]{2}", m[1]) else m[1]
        if not simples(q) or simples(q) not in base:
            faltam.append(q)
        return f"](#trecho={quote(re.sub(r'[*_`~]', '', q), safe='')})"

    out = re.sub(r"\]\(<#(?:trecho|passage)=([^>]*)>\)", troca, resumo)
    if faltam:
        sys.exit(f"Summary of {nome}: these passages are not in the document. Copy the exact text or fix the item:\n  - "
                 + "\n  - ".join(faltam))
    print(f"Summary of {nome}: {n} passages checked against the document")
    return out


def embutir(assets):
    """Put libraries and fonts inside the template, so the page works offline."""
    b64 = lambda b: base64.b64encode(b).decode()
    js = lambda n: (assets / "libraries" / f"{n}.js").read_text("utf-8")
    # inside <script>, these sequences would confuse the browser
    embutido = lambda n: re.sub(r"<(!--|/?script)", r"\\x3c\1", js(n), flags=re.I)
    fonte = lambda arq, fam, estilo="normal": (
        f"@font-face{{font-family:'{fam}';font-style:{estilo};font-weight:300 900;font-display:swap;"
        f"src:url(data:font/woff2;base64,{b64((assets / 'screen-fonts' / arq).read_bytes())}) format('woff2')}}")
    troca = {
        "__FONTES_TELA__": fonte("figtree.woff2", "Figtree") + fonte("figtree-italico.woff2", "Figtree", "italic")
        + fonte("jetbrains-mono.woff2", "JetBrains Mono") + fonte("virgil.woff2", "Grifo Hand"),
        "__FONTS__": (assets / "pdf-fonts.json").read_text("utf-8"),
        "__LIBS__": json.dumps({n: b64(gzip.compress(js(n).encode(), 9, mtime=0)) for n in ("mermaid", "pdfmake", "docx", "katex")}),
        "__MARKED__": embutido("marked"), "__ROUGH__": embutido("rough"), "__DOMPURIFY__": embutido("dompurify"), "__HIGHLIGHT__": embutido("highlight"),
    }
    modelo = (assets / "reader.html").read_text("utf-8")
    return re.sub("|".join(troca), lambda m: troca[m[0]], modelo)


TIPOS = {"client", "gateway", "service", "worker", "database", "cache", "queue", "storage", "external"}


def trecho(d):
    """The passage that backs a component, note or step: "passage" in English, "trecho" in Portuguese."""
    t = d.get("passage", d.get("trecho")) if isinstance(d, dict) else None
    if isinstance(d, dict) and t is not None:
        d["trecho"] = t
        d.pop("passage", None)
    return str(t or "")


def arquitetura(texto, src, nome):
    """Check the system diagram: valid types, links between existing components and a real passage of the document for each component."""
    try:
        a = json.loads(texto)
    except json.JSONDecodeError as e:
        sys.exit(f"Architecture of {nome}: invalid JSON ({e})")
    nos = a.get("nodes") if isinstance(a, dict) else None
    if not isinstance(nos, list) or len(nos) < 2:
        sys.exit(f'Architecture of {nome}: "nodes" needs at least 2 components')
    base, ids, erros = simples(src), set(), []
    no_texto = lambda t: simples(t) and simples(t) in base
    for n in nos:
        i = n.get("id") if isinstance(n, dict) else None
        if not i or i in ids:
            erros.append(f"missing or repeated id: {i!r}")
            continue
        ids.add(i)
        if n.get("type") not in TIPOS:
            erros.append(f"{i}: type must be one of {', '.join(sorted(TIPOS))}")
        t = trecho(n)
        if not no_texto(t):
            erros.append(f"{i}: passage is not in the document: {t!r}")
    for t in a.get("notes") or []:
        if not isinstance(t, dict) or not t.get("text"):
            erros.append(f"note without text: {t!r}")
            continue
        if t.get("near") and t["near"] not in ids:
            erros.append(f"note attached to a component that does not exist: {t['near']!r}")
        if not no_texto(trecho(t)):
            erros.append(f"note {t['text']!r}: passage is not in the document: {trecho(t)!r}")
    arestas = a.get("edges") or []
    for e in arestas:
        if not isinstance(e, dict) or e.get("from") not in ids or e.get("to") not in ids:
            erros.append(f"connection between components that do not exist: {e!r}")
    grupos = {g.get("id") for g in a.get("groups") or [] if isinstance(g, dict) and g.get("id")}
    for n in nos:
        if not isinstance(n, dict):
            continue
        if n.get("group") and n["group"] not in grupos:
            erros.append(f"{n.get('id')}: group {n['group']!r} is not in \"groups\"")
        if n.get("status", "live") not in ("live", "future", "deprecated"):
            erros.append(f"{n.get('id')}: status must be live, future or deprecated")
    fluxos = a.get("flows") or []
    for f in fluxos:
        passos = f.get("steps") if isinstance(f, dict) else None
        if not isinstance(passos, list) or len(passos) < 2:
            erros.append(f"flow {f.get('name') if isinstance(f, dict) else f!r}: needs at least 2 steps")
            continue
        for s in passos:
            if not isinstance(s, dict) or s.get("from") not in ids or s.get("to") not in ids or not s.get("text"):
                erros.append(f"flow {f.get('name')!r}: step with a component that does not exist, or without text: {s!r}")
            elif not no_texto(trecho(s)):
                erros.append(f"flow {f.get('name')!r}: passage is not in the document: {trecho(s)!r}")
    if erros:
        sys.exit(f"Architecture of {nome}: fix these and run again. If a passage is missing, check that the component really is in the text.\n  - " + "\n  - ".join(erros))
    print(f"Architecture of {nome}: {len(nos)} components, {len(arestas)} connections and {len(fluxos)} flows checked")
    return a


def main():
    a = argparse.ArgumentParser(description="Build the Grifo reader page.")
    a.add_argument("arquivos", nargs="+", metavar="file.md")
    a.add_argument("-o", "--output", "--saida", dest="saida", metavar="PAGE.html", default="grifo.html")
    a.add_argument("--title", "--titulo", dest="titulo", metavar="TITLE")
    a.add_argument("--lang", "--idioma", dest="idioma", choices=["auto", "pt", "en"], default="auto", help="interface language; auto follows the browser")
    a.add_argument("--summary", "--resumo", dest="resumo", metavar="SUMMARY.md", action="append", default=[])
    a.add_argument("--map", "--mapa", dest="mapa", metavar="MAP.md", action="append", default=[])
    a.add_argument("--architecture", "--arquitetura", dest="arquitetura", metavar="ARCHITECTURE.json", action="append", default=[])
    x = a.parse_args()
    res, mapa = por_doc(x.resumo, x.arquivos, "summary"), por_doc(x.mapa, x.arquivos, "map")
    arq = por_doc(x.arquitetura, x.arquivos, "architecture")

    docs = []
    for f in x.arquivos:
        src, nome = ler(f), Path(f).name
        if not src.strip():
            sys.exit(f"Empty file: {f}")
        d = {"id": "e" + hashlib.sha256((nome + "\0" + src).encode()).hexdigest()[:12], "name": nome, "src": src}
        if nome in res:
            d["summary"] = ligar(res[nome], src, nome)
        if nome in arq:
            d["arch"] = arquitetura(arq[nome], src, nome)
        if nome in mapa:
            d["map"] = mapa[nome]
        docs.append(d)
        tit = len(re.findall(r"^#{1,6}\s+\S", re.sub(r"^(```|~~~).*?^\1", "", src, flags=re.S | re.M), re.M))
        itens = len(re.findall(r"^\s*(?:[-*+]|\d+[.)])\s+\S", src, re.M))
        palavras = len(re.findall(r"\w+", src))
        print(f"{nome}: {palavras} words, {tit} headings, {itens} list items")
        if tit < 3 and "map" not in d:
            print("  Few headings: the automatic mind map will be thin. Write one with --map.")

    modelo = embutir(Path(__file__).resolve().parent.parent / "assets")
    dados = json.dumps(docs, ensure_ascii=False).replace("<", "\\u003c")
    titulo = html.escape(x.titulo or Path(docs[0]["name"]).stem)
    partes = modelo.split("__DOCS__")
    assert len(partes) == 2, "damaged template"
    Path(x.saida).write_text(partes[0].replace("__TITLE__", titulo).replace("__IDIOMA__", x.idioma) + dados + partes[1], "utf-8")
    print(f"Done: {Path(x.saida).resolve()}")


if __name__ == "__main__":
    main()
