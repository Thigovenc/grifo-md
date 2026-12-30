#!/usr/bin/env python3
"""Tests Grifo in a real browser.

    pip install playwright && playwright install chromium
    python3 tests/run_tests.py

The internet is blocked, and the test fails if the page tries to use it. Claude's answers are simulated.
Most browser checks run on the Portuguese fixtures in tests/fixtures (Portuguese interface);
the English examples in examples/ are checked at the end.
"""
import asyncio, json, subprocess, sys, tempfile, zipfile
from pathlib import Path
from playwright.async_api import async_playwright

RAIZ = Path(__file__).resolve().parent.parent
pedidos = []
CLAUDE = """
const amostra = async (p, o = {}) => {
  const t = p.startsWith('Responda') ? 'Cresce **rápido**. [ver no texto](<#trecho=95% de (teste)>) E isto não. [ver no texto](<#trecho=não está no texto>)'
    : p.startsWith('Resuma') ? 'Um **teste**.\\n\\n- Existe. [ver no texto](<#trecho=95% de (teste)>)\\n- Inventado. [ver no texto](<#trecho=isto não existe>)'
    : p.startsWith('Explique') ? 'Explicação simples.' : '# Tema\\n## Um\\n- a\\n## Dois\\n- b';
  o.onText?.({text: t, delta: t}); return {text: t, truncated: false};
};
amostra.json = async () => ({nodes: [
  {id: 'api', name: 'API', type: 'service', trecho: 'Texto com 95% de (teste)'},
  {id: 'db', name: 'Banco', type: 'database', trecho: 'e mais palavras'},
  {id: 'x', name: 'Inventado', type: 'service', trecho: 'componente que não existe'}],
  edges: [{from: 'api', to: 'db', label: 'grava'}, {from: 'api', to: 'x'}]});
window.claude = {use: async n => n === 'sample' ? amostra : null}
"""
SELECIONAR = """([a, b]) => {
  const acha = q => { const w = document.createTreeWalker(document.querySelector('#art'), 4); while (w.nextNode()) { const i = w.currentNode.data.indexOf(q); if (i >= 0) return [w.currentNode, i]; } };
  const x = acha(a), y = acha(b), r = document.createRange(); r.setStart(...x); r.setEnd(y[0], y[1] + b.length);
  x[0].parentElement.scrollIntoView({block: 'center'}); getSelection().removeAllRanges(); getSelection().addRange(r); }"""
falhas = 0


def confere(nome, ok):
    global falhas
    falhas += not ok
    print("ok  " if ok else "FAIL", nome)


async def abrir(nav, html, claude=False, largura=1280, idioma="pt-BR"):
    ctx = await nav.new_context(viewport={"width": largura, "height": 850}, accept_downloads=True, locale=idioma,
                                permissions=["clipboard-read", "clipboard-write"])
    pg = await ctx.new_page()
    pg.on("pageerror", lambda e: confere(f"no page error: {e}", False))
    if claude:
        await pg.add_init_script(CLAUDE)

    async def rota(r):
        if r.request.url.startswith("http"):
            pedidos.append(r.request.url)
            return await r.abort()
        await r.continue_()
    await pg.route("**/*", rota)
    await pg.goto(html.as_uri())
    await pg.wait_for_selector("#art section")
    await pg.wait_for_timeout(600)
    return pg


async def main():
    tmp = Path(tempfile.mkdtemp())
    ex = RAIZ / "tests" / "fixtures"
    exemplos = RAIZ / "examples"
    montar = [sys.executable, str(RAIZ / "skill/grifo/scripts/build.py")]
    html = tmp / "grifo.html"
    subprocess.run([*montar, str(ex / "plano-de-lancamento.md"), str(ex / "teste-de-formatos.md"), str(ex / "plataforma-de-pedidos.md"),
                    "-o", str(html), "--resumo", str(ex / "plano-de-lancamento.resumo.md"),
                    "--arquitetura", "plataforma-de-pedidos.md=" + str(ex / "plataforma-de-pedidos.arquitetura.json")], check=True, stdout=subprocess.DEVNULL)
    arq_ruim = tmp / "arq.json"
    arq_ruim.write_text('{"nodes":[{"id":"a","name":"A","type":"service","trecho":"cria pedidos"},{"id":"b","name":"B","type":"service","trecho":"serviço que não existe"}],"edges":[]}', "utf-8")
    r = subprocess.run([*montar, str(ex / "plataforma-de-pedidos.md"), "-o", str(tmp / "y.html"), "--arquitetura", str(arq_ruim)], capture_output=True)
    confere("build.py rejects a component without a passage in the text", r.returncode != 0 and b"b: passage" in r.stderr)
    compose = tmp / "compose.md"
    compose.write_text("# Local\n\n```yaml\nservices:\n  api:\n    build: .\n    depends_on: [db, cache]\n  db:\n    image: postgres:16\n  cache:\n    image: redis:7\n```\n", "utf-8")
    ruim = tmp / "ruim.md"
    ruim.write_text("- x [v](<#trecho=frase inventada>)", "utf-8")
    r = subprocess.run([*montar, str(ex / "plano-de-lancamento.md"), "-o", str(tmp / "x.html"), "--resumo", str(ruim)], capture_output=True)
    confere("build.py rejects an invented quote", r.returncode != 0)
    sp = tmp / "spotify.html"
    subprocess.run([*montar, str(ex / "como-funciona-o-spotify.md"), "-o", str(sp), "--arquitetura", str(ex / "como-funciona-o-spotify.arquitetura.json")], check=True, stdout=subprocess.DEVNULL)
    k8s = tmp / "k8s.md"
    k8s.write_text("# Cluster\n\n```yaml\napiVersion: apps/v1\nkind: Deployment\nmetadata:\n  name: api\nspec:\n  template:\n    spec:\n      containers:\n        - name: api\n          image: loja/api:2\n          env:\n            - name: DB_HOST\n              value: postgres\n---\napiVersion: apps/v1\nkind: StatefulSet\nmetadata:\n  name: postgres\nspec:\n  template:\n    spec:\n      containers:\n        - name: db\n          image: postgres:16\n---\napiVersion: networking.k8s.io/v1\nkind: Ingress\nmetadata:\n  name: borda\nspec:\n  rules:\n    - http:\n        paths:\n          - backend:\n              service:\n                name: api\n```\n", "utf-8")
    tf = tmp / "tf.md"
    tf.write_text('# Infra\n\n```hcl\nresource "aws_lambda_function" "pedidos" {\n  environment { variables = { FILA = aws_sqs_queue.eventos.url, TABELA = aws_dynamodb_table.pedidos.name } }\n}\nresource "aws_sqs_queue" "eventos" {\n  name = "eventos"\n}\nresource "aws_dynamodb_table" "pedidos" {\n  name = "pedidos"\n}\nresource "aws_iam_role" "papel" {}\n```\n', "utf-8")
    corrido = tmp / "corrido.md"
    corrido.write_text("<script>window.INVADIU=1</script><img src=x onerror=\"window.INVADIU=1\">\n\n" + "Texto com 95% de (teste) e mais palavras. " * 30 + "\n\nA API grava no banco de dados, publica na fila e o worker lê do cache pelo gateway.", "utf-8")

    # explore mode: repository inventory and report check
    repo = tmp / "repo"
    (repo / "src").mkdir(parents=True)
    (repo / "package.json").write_text('{"name": "loja", "dependencies": {"express": "4"}, "scripts": {"start": "node src/app.js"}}', "utf-8")
    (repo / "src" / "app.js").write_text("const app = express()\napp.get('/pedidos', h)\napp.post('/pedidos', h)\napp.listen(3000)\n", "utf-8")
    (repo / "compose.yml").write_text("services:\n  api:\n    build: .\n  db:\n    image: postgres:16\n", "utf-8")
    (repo / ".env").write_text("SECRET_KEY=valor-que-nao-pode-aparecer-123\nDATABASE_URL=postgres://x\n", "utf-8")
    inv = subprocess.run([sys.executable, str(RAIZ / "skill/grifo/scripts/inventory.py"), str(repo)], capture_output=True, text=True).stdout
    confere("inventory finds routes, entry point and infrastructure", "POST   /pedidos" in inv and "src/app.js (Express)" in inv and "compose.yml" in inv)
    confere("inventory shows only variable names", "SECRET_KEY" in inv and "valor-que-nao-pode-aparecer" not in inv)
    conf = [sys.executable, str(RAIZ / "skill/grifo/scripts/check.py")]
    bons = [subprocess.run([*conf, str(ex / f)], capture_output=True, text=True) for f in ("explorar-full-stack-fastapi-template.md", "explorar-cadeia-do-cafe.md", "explorar-wikipedia.md")]
    bons += [subprocess.run([*conf, str(exemplos / f)], capture_output=True, text=True) for f in ("explore-nubank.md", "explore-wikipedia.md", "explore-coffee-supply-chain.md", "explore-full-stack-fastapi-template.md")]
    confere("example reports pass the check, in Portuguese and English", all(r.returncode == 0 and "All good" in r.stdout for r in bons))
    fraco = tmp / "fraco.md"
    fraco.write_text("# Título\n\nCurto.\n\n## Parte 1\n\nTalvez. Provavelmente. Parece que sim. Talvez não.\n\n#### Pulo\n\nTODO\n", "utf-8")
    r = subprocess.run([*conf, str(fraco)], capture_output=True, text=True)
    confere("check points out what is missing", r.returncode == 1 and "Sources" in r.stdout and "summary at the top" in r.stdout and "Skips a level" in r.stdout and "Generic heading" in r.stdout)

    async with async_playwright() as p:
        nav = await p.chromium.launch()
        pg = await abrir(nav, html)

        # reading and summary
        confere("screen fonts loaded", await pg.evaluate("document.fonts.check('800 40px Figtree') && [...document.fonts].some(f => f.family.includes('Figtree') && f.status === 'loaded')"))
        confere("diagram drawn", await pg.locator(".dia svg").count() == 1)
        confere("title on the cover", "agendamento" in await pg.inner_text("#ttl"))
        await pg.locator("#sumB a").first.click()
        confere("summary leads to the passage", await pg.inner_text("mark.src") == "40 salões ativos no fim da sexta semana")
        await pg.fill("#q", "lembrete"); await pg.wait_for_timeout(350)
        confere("text search", (await pg.inner_text("#qn")).startswith("1 de"))

        # highlights and editing
        await pg.evaluate(SELECIONAR, ["salões com 2", "menos de um minuto"]); await pg.wait_for_timeout(350)
        await pg.click("#pop >> text=Anotar"); await pg.fill("#note", "Conferir"); await pg.click("#pop >> text=Pronto")
        confere("highlight with a note", "Conferir" in await pg.inner_text("#hls"))
        await pg.click("[data-view=raw]")
        await pg.fill("#src", (await pg.input_value("#src")).replace("## Riscos", "## Riscos novos"))
        await pg.reload(); await pg.wait_for_timeout(700)
        confere("edit and highlight survive a reload", "Riscos novos" in await pg.inner_text("#toc") and "Conferir" in await pg.inner_text("#hls"))
        await pg.click("[data-view=raw]"); await pg.click("#undoEd"); await pg.click("[data-view=read]")
        confere("goes back to the original", "Riscos novos" not in await pg.inner_text("#toc"))

        # map
        await pg.click("[data-view=map]"); await pg.fill("#mq", "horario"); await pg.wait_for_timeout(350)
        confere("map search ignores accents", (await pg.inner_text("#mqn")).startswith("1 de"))
        await pg.fill("#mq", ""); await pg.wait_for_timeout(300); await pg.click("#zf")
        await pg.click('g[aria-label="Riscos"]'); await pg.click("#pfo")
        confere("focus on one branch", await pg.locator("g[data-n]").count() == 7)

        # system
        confere("no System tab for a non-technical document", not await pg.is_visible("#varq"))
        await pg.click("#docs li:nth-child(3) .d"); await pg.wait_for_timeout(400); await pg.click("#varq"); await pg.wait_for_timeout(400)
        confere("system diagram with 14 components, one of them planned", await pg.locator("#ag g[data-a]").count() == 14 and await pg.locator("#ag g[aria-label*=futuro]").count() == 1)
        await pg.click('#ag g[aria-label^="Serviço de pedidos"]'); await pg.wait_for_timeout(200)
        confere("panel shows the connections", "gRPC" in await pg.inner_text("#apb"))
        await pg.click("#apgo"); await pg.wait_for_timeout(300)
        confere("component leads to its passage", await pg.inner_text("mark.src") == "cria pedidos e grava no PostgreSQL")
        await pg.click("#varq"); await pg.click("#amer"); await pg.wait_for_timeout(200)
        mer = await pg.evaluate("navigator.clipboard.readText()")
        confere("copies the diagram as Mermaid", mer.startswith("```mermaid\nflowchart LR") and "-.->" in mer)
        await pg.click("#aflow"); await pg.wait_for_timeout(200)
        confere("flow with numbered steps", await pg.locator("#ag g[data-s]").count() == 7 and await pg.inner_text("#fstep") == "Passo 1 de 7")
        await pg.click("#fnext"); await pg.click("#fnext")
        confere("flow step lights up the connection", await pg.locator("#ag g.flowing").count() >= 1 and "gRPC" in await pg.inner_text("#ftext"))
        await pg.click("#fsrc"); await pg.wait_for_timeout(300)
        confere("step leads to its passage", await pg.inner_text("mark.src") == "O serviço de pedidos chama o serviço de pagamentos via gRPC")
        await pg.click("#varq"); await pg.wait_for_timeout(200)
        confere("flow stays open when coming back", await pg.is_visible("#fcard"))
        await pg.click("#fseq"); await pg.wait_for_timeout(200)
        await pg.click("#amer"); await pg.wait_for_timeout(200)
        confere("flow becomes a sequence diagram", (await pg.evaluate("navigator.clipboard.readText()")).startswith("```mermaid\nsequenceDiagram"))
        await pg.click("#fclose")
        caixa = await pg.locator('#ag g[data-a][aria-label^="Redis"]').bounding_box()
        await pg.mouse.move(caixa["x"] + 20, caixa["y"] + 20); await pg.mouse.down(); await pg.mouse.move(caixa["x"] + 180, caixa["y"] + 120, steps=6); await pg.mouse.up()
        await pg.reload(); await pg.wait_for_timeout(700); await pg.click("#varq"); await pg.wait_for_timeout(400)
        confere("dragged component stays in place", await pg.is_visible("#areset"))
        await pg.click("#areset"); confere("goes back to the automatic layout", not await pg.is_visible("#areset"))
        async with pg.expect_download() as d:
            await pg.click("#aexc")
        exc = json.loads(Path(await (await d.value).path()).read_text("utf-8"))
        confere("exports to Excalidraw", exc["type"] == "excalidraw" and sum(e["type"] == "arrow" for e in exc["elements"]) == 13)
        await pg.click("[data-am=data]"); await pg.wait_for_timeout(300)
        confere("SQL tables become a data diagram", await pg.locator("#ag g[data-t2]").count() == 5 and "5 tabelas" in await pg.inner_text("#anote"))
        await pg.click('#ag g[aria-label="Tabela itens_pedido"]')
        confere("table shows its keys", "aponta para produtos" in await pg.inner_text("#apb"))
        await pg.click("#acl"); await pg.click("[data-am=sys]")
        await pg.click("[data-view=map]"); await pg.click('[data-lv="99"]')
        confere("map includes table and code", await pg.locator('#g g[aria-label^="Tabela: Decisão"]').count() == 1 and await pg.locator('#g g[aria-label^="Código yaml"]').count() == 1)
        await pg.click("#export"); await pg.click("#exF [value=pdf]")
        async with pg.expect_download(timeout=60000) as d:
            await pg.click("#exGo")
        arq = tmp / "sistema.pdf"; await (await d.value).save_as(arq)
        confere("PDF with the system diagram", b"Diagrama do sistema" in arq.read_bytes() or arq.stat().st_size > 60000)
        if await pg.is_visible("#exNo"):
            await pg.click("#exNo")
        await pg.set_input_files("#file", str(compose)); await pg.wait_for_timeout(500); await pg.click("#varq"); await pg.wait_for_timeout(300)
        confere("diagram built from docker-compose", await pg.locator("#ag g[data-a]").count() == 3 and "docker-compose" in await pg.inner_text("#anote"))
        for f, n in ((k8s, 3), (tf, 3)):
            await pg.set_input_files("#file", str(f)); await pg.wait_for_timeout(500); await pg.click("#varq"); await pg.wait_for_timeout(300)
            confere(f"diagram built from {f.stem}", await pg.locator("#ag g[data-a]").count() == n and await pg.locator("#ag path[marker-end], #ag g:not([data-a]) path").count() > 0)
        await pg.click("[data-view=read]")

        # reading: formulas, zoomed diagram, presentation, compare
        await pg.click("#docs li:nth-child(2) .d"); await pg.wait_for_timeout(900)
        confere("formulas in MathML", await pg.locator("#art math").count() == 2 and "R$ 10" in await pg.inner_text("#art"))
        await pg.click("#docs li:nth-child(1) .d"); await pg.wait_for_timeout(900)
        await pg.click(".dia"); await pg.wait_for_timeout(200)
        confere("diagram zoomed", await pg.is_visible("#zv") and await pg.locator("#zvb svg").count() == 1)
        await pg.keyboard.press("Escape")
        await pg.click("#present"); await pg.wait_for_timeout(300); await pg.keyboard.press("ArrowRight")
        confere("presentation with one slide per section", (await pg.inner_text("#shc")).startswith("2 / ") and "Resumo" in await pg.inner_text("#shs h1"))
        await pg.keyboard.press("Escape")
        confere("leaves the presentation", not await pg.is_visible("#show"))
        await pg.click("[data-view=map]"); await pg.click('[data-lv="2"]'); await pg.click('g[aria-label="Riscos"]')
        await pg.click("#pren"); await pg.fill("#pin", "Riscos e cuidados"); await pg.keyboard.press("Enter"); await pg.wait_for_timeout(300)
        confere("renames from the map", "## Riscos e cuidados" in await pg.input_value("#src"))
        await pg.click('g[aria-label="Riscos e cuidados"]'); await pg.click("#pup"); await pg.wait_for_timeout(300)
        t = await pg.input_value("#src")
        confere("moves from the map", t.index("## Riscos e cuidados") < t.index("## O que falta fazer"))
        await pg.click("[data-view=read]"); await pg.click("#compare"); await pg.wait_for_timeout(300)
        await pg.select_option("#cmsel", label="teste-de-formatos.md"); await pg.wait_for_timeout(300)
        confere("compares two documents", await pg.locator("#cmb .ad").count() > 10 and "Seções novas" in await pg.inner_text("#cms"))
        await pg.keyboard.press("Escape")
        await pg.click("[data-view=raw]"); await pg.click("#undoEd"); await pg.click("[data-view=read]")

        # groups
        ps = await abrir(nav, sp)
        await ps.click("#varq"); await ps.wait_for_timeout(500); await ps.click("[data-al=overview]"); await ps.wait_for_timeout(300)
        confere("overview merges the groups", await ps.locator("#ag g[data-a][aria-label$=Grupo]").count() == 3)
        await ps.click('#ag g[aria-label^="Backend de serviços"]'); await ps.click("#apgo"); await ps.wait_for_timeout(300)
        confere("opens a group", await ps.locator('#ag g[aria-label^="Serviço de contas"]').count() == 1)
        await ps.click("[data-al=all]")
        confere("deprecated component is marked", await ps.locator("#ag g[aria-label*=descontinuado]").count() == 1)
        await ps.close()

        # export, outside Claude
        for doc in (1, 2):
            await pg.click(f"#docs li:nth-child({doc}) .d"); await pg.wait_for_timeout(400)
            for f, inicio in (("pdf", b"%PDF"), ("docx", b"PK"), ("html", b"<!DOCTYPE"), ("md", b"")):
                await pg.click("#export"); await pg.click(f"#exF [value={f}]")
                if f != "md":
                    await pg.check("#exMap")
                async with pg.expect_download(timeout=60000) as d:
                    await pg.click("#exGo")
                arq = tmp / f"{doc}.{f}"; await (await d.value).save_as(arq)
                b = arq.read_bytes()
                confere(f"exports {f} of document {doc}", b.startswith(inicio) and len(b) > 400 and (f != "docx" or zipfile.ZipFile(arq).testzip() is None))
                if await pg.is_visible("#exNo"):
                    await pg.click("#exNo")

        # safety
        await pg.set_input_files("#file", str(corrido)); await pg.wait_for_timeout(700)
        confere("code inside the .md does not run", await pg.evaluate("window.INVADIU") is None)
        confere("without Claude, the summarize button is hidden", not await pg.is_visible("#sumGo"))

        # with Claude
        pg = await abrir(nav, html, claude=True)
        await pg.set_input_files("#file", str(corrido)); await pg.wait_for_timeout(400)
        await pg.click("#sumGo"); await pg.wait_for_timeout(400)
        confere("only quotes that exist become links", await pg.locator("#sumB a").count() == 1)
        await pg.click("[data-view=map]"); await pg.click("#aimap"); await pg.wait_for_timeout(400)
        confere("map built by Claude", await pg.locator("g[data-n]").count() == 5)
        await pg.click("#varq"); await pg.click("#aigo"); await pg.wait_for_timeout(500)
        await pg.click("[data-view=read]"); await pg.fill("#askQ", "Como cresce?"); await pg.press("#askQ", "Enter"); await pg.wait_for_timeout(400)
        confere("question to the document with a checked passage", await pg.locator("#askL a").count() == 1 and "Como cresce?" in await pg.inner_text("#askL"))
        await pg.reload(); await pg.wait_for_timeout(700)
        confere("answer is saved", "rápido" in await pg.inner_text("#askL"))
        await pg.click("#varq"); await pg.wait_for_timeout(200)
        confere("Claude builds the system and the invented part is dropped", await pg.locator("#ag g[data-a]").count() == 2 and "1 componente foi descartado" in await pg.inner_text("#anote"))

        # compare the system between versions
        v1, v2 = tmp / "v1.md", tmp / "v2.md"
        v1.write_text(compose.read_text("utf-8"), "utf-8")
        v2.write_text("# Local\n\n```yaml\nservices:\n  api:\n    build: .\n    depends_on: [db, fila]\n  db:\n    image: postgres:17\n  fila:\n    image: rabbitmq:3\n```\n", "utf-8")
        pc = await abrir(nav, html)
        await pc.set_input_files("#file", str(v1)); await pc.wait_for_timeout(300); await pc.set_input_files("#file", str(v2)); await pc.wait_for_timeout(400)
        await pc.click("#compare"); await pc.select_option("#cmsel", label="v1.md"); await pc.click("[data-cm=sys]"); await pc.wait_for_timeout(300)
        lado = await pc.inner_text("#cms")
        confere("compares the diagram between versions", "fila" in lado.split("Componentes removidos")[0] and "cache" in lado.split("Componentes removidos")[1] and "postgres:16 → postgres:17" in lado
                 and await pc.locator("#cmd svg").count() == 1)
        await pc.close()

        # in English
        pe = await abrir(nav, html, idioma="en-US")
        confere("English interface when the browser is in English", await pe.inner_text("[data-view=read]") == "Read" and "words" in await pe.inner_text("#info")
                 and await pe.get_attribute("#q", "placeholder") == "Search the text")
        confere("the document is not translated", "agendamento" in await pe.inner_text("#ttl"))
        await pe.click("#langB"); await pe.wait_for_timeout(900)
        confere("button switches to Portuguese", await pe.inner_text("[data-view=read]") == "Leitura")
        await pe.close()

        # the English examples, built with --lang en
        en = tmp / "en.html"
        subprocess.run(["sh", str(RAIZ / "tools/build_site.sh")], check=True, stdout=subprocess.DEVNULL)
        en.write_bytes((RAIZ / "docs/index.html").read_bytes())
        pn = await abrir(nav, en)
        confere("--lang en sets English even in a Portuguese browser", await pn.inner_text("[data-view=read]") == "Read")
        await pn.locator("#sumB a").first.click()
        confere("English summary leads to the passage", (await pn.inner_text("mark.src")).startswith("143 million"))
        await pn.click("#varq"); await pn.wait_for_timeout(500); await pn.click("[data-al=overview]"); await pn.wait_for_timeout(300)
        confere("Nubank overview has one block per group", await pn.locator("#ag g[data-a][aria-label$=Group]").count() == 5)
        await pn.click("[data-al=all]"); await pn.click("#aflow"); await pn.wait_for_timeout(200)
        confere("Nubank card purchase flow", await pn.inner_text("#fstep") == "Step 1 of 6" and "authorization" in await pn.inner_text("#ftext"))
        await pn.close()

        # phone
        pg = await abrir(nav, html, largura=390)
        confere("fits on a phone", await pg.evaluate("document.documentElement.scrollWidth") == 390)
        confere(f"no internet access {pedidos[:2] or ''}", not pedidos)
        await nav.close()
    print("\nAll good." if not falhas else f"\n{falhas} failure(s).")
    sys.exit(bool(falhas))


asyncio.run(main())
