#!/usr/bin/env python3
"""Monta o leitor com um ou mais .md embutidos.

Uso:
  python3 montar.py arquivo.md [outro.md ...] -o leitor.html
      [--titulo "Nome da página"] [--resumo resumo.md] [--mapa mapa.md] [--arquitetura arquitetura.json]

--resumo, --mapa e --arquitetura valem para o primeiro arquivo. Para os outros, repita a opção
com o nome do arquivo na frente: --resumo outro.md=resumo2.md
"""
import argparse, base64, gzip, hashlib, html, json, re, sys
from pathlib import Path
from urllib.parse import quote, unquote


def ler(p):
    p = Path(p)
    if not p.is_file():
        sys.exit(f"Arquivo não encontrado: {p}")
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
            sys.exit(f"--{rotulo}: '{alvo}' não é um dos arquivos informados ({', '.join(nomes)})")
        out[alvo] = ler(caminho)
    return out


def simples(t):
    """Texto como aparece na página: sem marcas de Markdown, espaços juntos, minúsculas."""
    t = re.sub(r"!?\[([^\]]*)\]\([^)]*\)", r"\1", t)
    t = re.sub(r"^\s*(?:#{1,6}|>+|[-*+]|\d+[.)])\s+(?:\[[ xX]\]\s+)?", "", t, flags=re.M)
    t = re.sub(r"[*_`~|\\]", " ", html.unescape(t))
    return re.sub(r"\s+", "", t).lower()


def ligar(resumo, src, nome):
    """Confere se cada trecho citado existe no documento e prepara o link."""
    base, faltam, n = simples(src), [], 0

    def troca(m):
        nonlocal n
        n += 1
        q = unquote(m[1]) if re.search(r"%[0-9A-Fa-f]{2}", m[1]) else m[1]
        if not simples(q) or simples(q) not in base:
            faltam.append(q)
        return f"](#trecho={quote(re.sub(r'[*_`~]', '', q), safe='')})"

    out = re.sub(r"\]\(<#trecho=([^>]*)>\)", troca, resumo)
    if faltam:
        sys.exit(f"Resumo de {nome}: estes trechos não estão no documento. Copie o texto exato ou corrija o item:\n  - "
                 + "\n  - ".join(faltam))
    print(f"Resumo de {nome}: {n} trechos conferidos no documento")
    return out


def embutir(assets):
    """Põe bibliotecas e fontes dentro do modelo, para a página funcionar sem internet."""
    b64 = lambda b: base64.b64encode(b).decode()
    js = lambda n: (assets / "bibliotecas" / f"{n}.js").read_text("utf-8")
    # dentro de <script>, estas sequências confundiriam o navegador
    embutido = lambda n: re.sub(r"<(!--|/?script)", r"\\x3c\1", js(n), flags=re.I)
    fonte = lambda arq, fam, estilo="normal": (
        f"@font-face{{font-family:'{fam}';font-style:{estilo};font-weight:300 900;font-display:swap;"
        f"src:url(data:font/woff2;base64,{b64((assets / 'fontes-tela' / arq).read_bytes())}) format('woff2')}}")
    troca = {
        "__FONTES_TELA__": fonte("figtree.woff2", "Figtree") + fonte("figtree-italico.woff2", "Figtree", "italic")
        + fonte("jetbrains-mono.woff2", "JetBrains Mono") + fonte("virgil.woff2", "Grifo Hand"),
        "__FONTS__": (assets / "fontes-pdf.json").read_text("utf-8"),
        "__LIBS__": json.dumps({n: b64(gzip.compress(js(n).encode(), 9, mtime=0)) for n in ("mermaid", "pdfmake", "docx", "katex")}),
        "__MARKED__": embutido("marked"), "__ROUGH__": embutido("rough"), "__DOMPURIFY__": embutido("dompurify"), "__HIGHLIGHT__": embutido("highlight"),
    }
    modelo = (assets / "leitor.html").read_text("utf-8")
    return re.sub("|".join(troca), lambda m: troca[m[0]], modelo)


TIPOS = {"client", "gateway", "service", "worker", "database", "cache", "queue", "storage", "external"}


def arquitetura(texto, src, nome):
    """Confere o diagrama do sistema: tipos válidos, ligações entre componentes que existem e um trecho real do documento para cada componente."""
    try:
        a = json.loads(texto)
    except json.JSONDecodeError as e:
        sys.exit(f"Arquitetura de {nome}: JSON inválido ({e})")
    nos = a.get("nodes") if isinstance(a, dict) else None
    if not isinstance(nos, list) or len(nos) < 2:
        sys.exit(f'Arquitetura de {nome}: "nodes" precisa ter pelo menos 2 componentes')
    base, ids, erros = simples(src), set(), []
    for n in nos:
        i = n.get("id") if isinstance(n, dict) else None
        if not i or i in ids:
            erros.append(f"id ausente ou repetido: {i!r}")
            continue
        ids.add(i)
        if n.get("type") not in TIPOS:
            erros.append(f"{i}: type deve ser um de {', '.join(sorted(TIPOS))}")
        t = str(n.get("trecho") or "")
        if not simples(t) or simples(t) not in base:
            erros.append(f"{i}: trecho não está no documento: {t!r}")
    for t in a.get("notes") or []:
        if not isinstance(t, dict) or not t.get("text"):
            erros.append(f"nota sem texto: {t!r}")
            continue
        if t.get("near") and t["near"] not in ids:
            erros.append(f"nota ligada a componente que não existe: {t['near']!r}")
        if not simples(str(t.get("trecho") or "")) or simples(str(t.get("trecho") or "")) not in base:
            erros.append(f"nota {t['text']!r}: trecho não está no documento: {t.get('trecho')!r}")
    arestas = a.get("edges") or []
    for e in arestas:
        if not isinstance(e, dict) or e.get("from") not in ids or e.get("to") not in ids:
            erros.append(f"ligação entre componentes que não existem: {e!r}")
    grupos = {g.get("id") for g in a.get("groups") or [] if isinstance(g, dict) and g.get("id")}
    for n in nos:
        if not isinstance(n, dict):
            continue
        if n.get("group") and n["group"] not in grupos:
            erros.append(f"{n.get('id')}: grupo {n['group']!r} não está em \"groups\"")
        if n.get("status", "live") not in ("live", "future", "deprecated"):
            erros.append(f"{n.get('id')}: status deve ser live, future ou deprecated")
    fluxos = a.get("flows") or []
    for f in fluxos:
        passos = f.get("steps") if isinstance(f, dict) else None
        if not isinstance(passos, list) or len(passos) < 2:
            erros.append(f"fluxo {f.get('name') if isinstance(f, dict) else f!r}: precisa de pelo menos 2 passos")
            continue
        for s in passos:
            if not isinstance(s, dict) or s.get("from") not in ids or s.get("to") not in ids or not s.get("text"):
                erros.append(f"fluxo {f.get('name')!r}: passo com componente que não existe ou sem text: {s!r}")
            elif not simples(str(s.get("trecho") or "")) or simples(str(s.get("trecho") or "")) not in base:
                erros.append(f"fluxo {f.get('name')!r}: trecho não está no documento: {s.get('trecho')!r}")
    if erros:
        sys.exit(f"Arquitetura de {nome}: corrija e rode de novo. Se um trecho não existe, confira se o componente está mesmo no texto.\n  - " + "\n  - ".join(erros))
    print(f"Arquitetura de {nome}: {len(nos)} componentes, {len(arestas)} ligações e {len(fluxos)} fluxos conferidos")
    return a


def main():
    a = argparse.ArgumentParser()
    a.add_argument("arquivos", nargs="+")
    a.add_argument("-o", "--saida", default="leitor.html")
    a.add_argument("--titulo")
    a.add_argument("--idioma", choices=["auto", "pt", "en"], default="auto", help="idioma da interface; auto segue o navegador")
    a.add_argument("--resumo", action="append", default=[])
    a.add_argument("--mapa", action="append", default=[])
    a.add_argument("--arquitetura", action="append", default=[])
    x = a.parse_args()
    res, mapa = por_doc(x.resumo, x.arquivos, "resumo"), por_doc(x.mapa, x.arquivos, "mapa")
    arq = por_doc(x.arquitetura, x.arquivos, "arquitetura")

    docs = []
    for f in x.arquivos:
        src, nome = ler(f), Path(f).name
        if not src.strip():
            sys.exit(f"Arquivo vazio: {f}")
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
        print(f"{nome}: {palavras} palavras, {tit} títulos, {itens} itens de lista")
        if tit < 3 and "map" not in d:
            print("  Poucos títulos: o mapa automático fica pobre. Escreva um com --mapa.")

    modelo = embutir(Path(__file__).resolve().parent.parent / "assets")
    dados = json.dumps(docs, ensure_ascii=False).replace("<", "\\u003c")
    titulo = html.escape(x.titulo or Path(docs[0]["name"]).stem)
    partes = modelo.split("__DOCS__")
    assert len(partes) == 2, "modelo danificado"
    Path(x.saida).write_text(partes[0].replace("__TITLE__", titulo).replace("__IDIOMA__", x.idioma) + dados + partes[1], "utf-8")
    print(f"Pronto: {Path(x.saida).resolve()}")


if __name__ == "__main__":
    main()
