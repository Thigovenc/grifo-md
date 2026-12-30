#!/usr/bin/env python3
"""Testa o Grifo em um navegador de verdade.

    pip install playwright && playwright install chromium
    python3 testes/testar.py

Toda a internet fica bloqueada, e o teste falha se a página tentar usá-la. As respostas do Claude são simuladas.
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
    print("ok   " if ok else "FALHA", nome)


async def abrir(nav, html, claude=False, largura=1280, idioma="pt-BR"):
    ctx = await nav.new_context(viewport={"width": largura, "height": 850}, accept_downloads=True, locale=idioma,
                                permissions=["clipboard-read", "clipboard-write"])
    pg = await ctx.new_page()
    pg.on("pageerror", lambda e: confere(f"sem erro na página: {e}", False))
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
    ex = RAIZ / "exemplos"
    montar = [sys.executable, str(RAIZ / "skill/grifo/scripts/montar.py")]
    html = tmp / "grifo.html"
    subprocess.run([*montar, str(ex / "plano-de-lancamento.md"), str(ex / "teste-de-formatos.md"), str(ex / "plataforma-de-pedidos.md"),
                    "-o", str(html), "--resumo", str(ex / "plano-de-lancamento.resumo.md"),
                    "--arquitetura", "plataforma-de-pedidos.md=" + str(ex / "plataforma-de-pedidos.arquitetura.json")], check=True, stdout=subprocess.DEVNULL)
    arq_ruim = tmp / "arq.json"
    arq_ruim.write_text('{"nodes":[{"id":"a","name":"A","type":"service","trecho":"cria pedidos"},{"id":"b","name":"B","type":"service","trecho":"serviço que não existe"}],"edges":[]}', "utf-8")
    r = subprocess.run([*montar, str(ex / "plataforma-de-pedidos.md"), "-o", str(tmp / "y.html"), "--arquitetura", str(arq_ruim)], capture_output=True)
    confere("montar.py recusa componente sem trecho no texto", r.returncode != 0 and b"b: trecho" in r.stderr)
    compose = tmp / "compose.md"
    compose.write_text("# Local\n\n```yaml\nservices:\n  api:\n    build: .\n    depends_on: [db, cache]\n  db:\n    image: postgres:16\n  cache:\n    image: redis:7\n```\n", "utf-8")
    ruim = tmp / "ruim.md"
    ruim.write_text("- x [v](<#trecho=frase inventada>)", "utf-8")
    r = subprocess.run([*montar, str(ex / "plano-de-lancamento.md"), "-o", str(tmp / "x.html"), "--resumo", str(ruim)], capture_output=True)
    confere("montar.py recusa citação inventada", r.returncode != 0)
    sp = tmp / "spotify.html"
    subprocess.run([*montar, str(ex / "como-funciona-o-spotify.md"), "-o", str(sp), "--arquitetura", str(ex / "como-funciona-o-spotify.arquitetura.json")], check=True, stdout=subprocess.DEVNULL)
    k8s = tmp / "k8s.md"
    k8s.write_text("# Cluster\n\n```yaml\napiVersion: apps/v1\nkind: Deployment\nmetadata:\n  name: api\nspec:\n  template:\n    spec:\n      containers:\n        - name: api\n          image: loja/api:2\n          env:\n            - name: DB_HOST\n              value: postgres\n---\napiVersion: apps/v1\nkind: StatefulSet\nmetadata:\n  name: postgres\nspec:\n  template:\n    spec:\n      containers:\n        - name: db\n          image: postgres:16\n---\napiVersion: networking.k8s.io/v1\nkind: Ingress\nmetadata:\n  name: borda\nspec:\n  rules:\n    - http:\n        paths:\n          - backend:\n              service:\n                name: api\n```\n", "utf-8")
    tf = tmp / "tf.md"
    tf.write_text('# Infra\n\n```hcl\nresource "aws_lambda_function" "pedidos" {\n  environment { variables = { FILA = aws_sqs_queue.eventos.url, TABELA = aws_dynamodb_table.pedidos.name } }\n}\nresource "aws_sqs_queue" "eventos" {\n  name = "eventos"\n}\nresource "aws_dynamodb_table" "pedidos" {\n  name = "pedidos"\n}\nresource "aws_iam_role" "papel" {}\n```\n', "utf-8")
    corrido = tmp / "corrido.md"
    corrido.write_text("<script>window.INVADIU=1</script><img src=x onerror=\"window.INVADIU=1\">\n\n" + "Texto com 95% de (teste) e mais palavras. " * 30 + "\n\nA API grava no banco de dados, publica na fila e o worker lê do cache pelo gateway.", "utf-8")

    # modo explorar: inventário de repositório e conferência do relatório
    repo = tmp / "repo"
    (repo / "src").mkdir(parents=True)
    (repo / "package.json").write_text('{"name": "loja", "dependencies": {"express": "4"}, "scripts": {"start": "node src/app.js"}}', "utf-8")
    (repo / "src" / "app.js").write_text("const app = express()\napp.get('/pedidos', h)\napp.post('/pedidos', h)\napp.listen(3000)\n", "utf-8")
    (repo / "compose.yml").write_text("services:\n  api:\n    build: .\n  db:\n    image: postgres:16\n", "utf-8")
    (repo / ".env").write_text("SECRET_KEY=valor-que-nao-pode-aparecer-123\nDATABASE_URL=postgres://x\n", "utf-8")
    inv = subprocess.run([sys.executable, str(RAIZ / "skill/grifo/scripts/inventario.py"), str(repo)], capture_output=True, text=True).stdout
    confere("inventário acha rotas, entrada e infraestrutura", "POST   /pedidos" in inv and "src/app.js (Express)" in inv and "compose.yml" in inv)
    confere("inventário mostra só o nome das variáveis", "SECRET_KEY" in inv and "valor-que-nao-pode-aparecer" not in inv)
    conf = [sys.executable, str(RAIZ / "skill/grifo/scripts/conferir.py")]
    bons = [subprocess.run([*conf, str(ex / f)], capture_output=True, text=True) for f in ("explorar-full-stack-fastapi-template.md", "explorar-cadeia-do-cafe.md", "explorar-wikipedia.md")]
    confere("relatórios de exemplo passam na conferência", all(r.returncode == 0 and "Tudo certo" in r.stdout for r in bons))
    fraco = tmp / "fraco.md"
    fraco.write_text("# Título\n\nCurto.\n\n## Parte 1\n\nTalvez. Provavelmente. Parece que sim. Talvez não.\n\n#### Pulo\n\nTODO\n", "utf-8")
    r = subprocess.run([*conf, str(fraco)], capture_output=True, text=True)
    confere("conferência aponta o que falta", r.returncode == 1 and "Fontes" in r.stdout and "resumo no topo" in r.stdout and "Pula de nível" in r.stdout and "genérico" in r.stdout)

    async with async_playwright() as p:
        nav = await p.chromium.launch()
        pg = await abrir(nav, html)

        # leitura e resumo
        confere("fontes da tela carregadas", await pg.evaluate("document.fonts.check('800 40px Figtree') && [...document.fonts].some(f => f.family.includes('Figtree') && f.status === 'loaded')"))
        confere("diagrama desenhado", await pg.locator(".dia svg").count() == 1)
        confere("título na capa", "agendamento" in await pg.inner_text("#ttl"))
        await pg.locator("#sumB a").first.click()
        confere("resumo leva ao trecho", await pg.inner_text("mark.src") == "40 salões ativos no fim da sexta semana")
        await pg.fill("#q", "lembrete"); await pg.wait_for_timeout(350)
        confere("busca no texto", (await pg.inner_text("#qn")).startswith("1 de"))

        # marcações e edição
        await pg.evaluate(SELECIONAR, ["salões com 2", "menos de um minuto"]); await pg.wait_for_timeout(350)
        await pg.click("#pop >> text=Anotar"); await pg.fill("#note", "Conferir"); await pg.click("#pop >> text=Pronto")
        confere("marcação com nota", "Conferir" in await pg.inner_text("#hls"))
        await pg.click("[data-view=raw]")
        await pg.fill("#src", (await pg.input_value("#src")).replace("## Riscos", "## Riscos novos"))
        await pg.reload(); await pg.wait_for_timeout(700)
        confere("edição e marcação sobrevivem ao recarregar", "Riscos novos" in await pg.inner_text("#toc") and "Conferir" in await pg.inner_text("#hls"))
        await pg.click("[data-view=raw]"); await pg.click("#undoEd"); await pg.click("[data-view=read]")
        confere("volta ao original", "Riscos novos" not in await pg.inner_text("#toc"))

        # mapa
        await pg.click("[data-view=map]"); await pg.fill("#mq", "horario"); await pg.wait_for_timeout(350)
        confere("busca no mapa sem acento", (await pg.inner_text("#mqn")).startswith("1 de"))
        await pg.fill("#mq", ""); await pg.wait_for_timeout(300); await pg.click("#zf")
        await pg.click('g[aria-label="Riscos"]'); await pg.click("#pfo")
        confere("foco em um ramo", await pg.locator("g[data-n]").count() == 7)

        # sistema
        confere("sem aba Sistema em documento não técnico", not await pg.is_visible("#varq"))
        await pg.click("#docs li:nth-child(3) .d"); await pg.wait_for_timeout(400); await pg.click("#varq"); await pg.wait_for_timeout(400)
        confere("diagrama do sistema com 14 componentes, um deles futuro", await pg.locator("#ag g[data-a]").count() == 14 and await pg.locator("#ag g[aria-label*=futuro]").count() == 1)
        await pg.click('#ag g[aria-label^="Serviço de pedidos"]'); await pg.wait_for_timeout(200)
        confere("painel mostra as ligações", "gRPC" in await pg.inner_text("#apb"))
        await pg.click("#apgo"); await pg.wait_for_timeout(300)
        confere("componente leva ao trecho", await pg.inner_text("mark.src") == "cria pedidos e grava no PostgreSQL")
        await pg.click("#varq"); await pg.click("#amer"); await pg.wait_for_timeout(200)
        mer = await pg.evaluate("navigator.clipboard.readText()")
        confere("copia o diagrama em Mermaid", mer.startswith("```mermaid\nflowchart LR") and "-.->" in mer)
        await pg.click("#aflow"); await pg.wait_for_timeout(200)
        confere("fluxo com os passos numerados", await pg.locator("#ag g[data-s]").count() == 7 and await pg.inner_text("#fstep") == "Passo 1 de 7")
        await pg.click("#fnext"); await pg.click("#fnext")
        confere("passo do fluxo acende a ligação", await pg.locator("#ag g.flowing").count() >= 1 and "gRPC" in await pg.inner_text("#ftext"))
        await pg.click("#fsrc"); await pg.wait_for_timeout(300)
        confere("passo leva ao trecho", await pg.inner_text("mark.src") == "O serviço de pedidos chama o serviço de pagamentos via gRPC")
        await pg.click("#varq"); await pg.wait_for_timeout(200)
        confere("fluxo continua aberto ao voltar", await pg.is_visible("#fcard"))
        await pg.click("#fseq"); await pg.wait_for_timeout(200)
        await pg.click("#amer"); await pg.wait_for_timeout(200)
        confere("fluxo vira diagrama de sequência", (await pg.evaluate("navigator.clipboard.readText()")).startswith("```mermaid\nsequenceDiagram"))
        await pg.click("#fclose")
        caixa = await pg.locator('#ag g[data-a][aria-label^="Redis"]').bounding_box()
        await pg.mouse.move(caixa["x"] + 20, caixa["y"] + 20); await pg.mouse.down(); await pg.mouse.move(caixa["x"] + 180, caixa["y"] + 120, steps=6); await pg.mouse.up()
        await pg.reload(); await pg.wait_for_timeout(700); await pg.click("#varq"); await pg.wait_for_timeout(400)
        confere("componente arrastado fica no lugar", await pg.is_visible("#areset"))
        await pg.click("#areset"); confere("volta ao arranjo automático", not await pg.is_visible("#areset"))
        async with pg.expect_download() as d:
            await pg.click("#aexc")
        exc = json.loads(Path(await (await d.value).path()).read_text("utf-8"))
        confere("exporta para o Excalidraw", exc["type"] == "excalidraw" and sum(e["type"] == "arrow" for e in exc["elements"]) == 13)
        await pg.click("[data-am=data]"); await pg.wait_for_timeout(300)
        confere("tabelas do SQL viram diagrama de dados", await pg.locator("#ag g[data-t2]").count() == 5 and "5 tabelas" in await pg.inner_text("#anote"))
        await pg.click('#ag g[aria-label="Tabela itens_pedido"]')
        confere("tabela mostra as chaves", "aponta para produtos" in await pg.inner_text("#apb"))
        await pg.click("#acl"); await pg.click("[data-am=sys]")
        await pg.click("[data-view=map]"); await pg.click('[data-lv="99"]')
        confere("mapa inclui tabela e código", await pg.locator('#g g[aria-label^="Tabela: Decisão"]').count() == 1 and await pg.locator('#g g[aria-label^="Código yaml"]').count() == 1)
        await pg.click("#export"); await pg.click("#exF [value=pdf]")
        async with pg.expect_download(timeout=60000) as d:
            await pg.click("#exGo")
        arq = tmp / "sistema.pdf"; await (await d.value).save_as(arq)
        confere("PDF com o diagrama do sistema", b"Diagrama do sistema" in arq.read_bytes() or arq.stat().st_size > 60000)
        if await pg.is_visible("#exNo"):
            await pg.click("#exNo")
        await pg.set_input_files("#file", str(compose)); await pg.wait_for_timeout(500); await pg.click("#varq"); await pg.wait_for_timeout(300)
        confere("diagrama sai do docker-compose", await pg.locator("#ag g[data-a]").count() == 3 and "docker-compose" in await pg.inner_text("#anote"))
        for f, n in ((k8s, 3), (tf, 3)):
            await pg.set_input_files("#file", str(f)); await pg.wait_for_timeout(500); await pg.click("#varq"); await pg.wait_for_timeout(300)
            confere(f"diagrama sai do {f.stem}", await pg.locator("#ag g[data-a]").count() == n and await pg.locator("#ag path[marker-end], #ag g:not([data-a]) path").count() > 0)
        await pg.click("[data-view=read]")

        # leitura: fórmulas, diagrama ampliado, apresentação, comparar
        await pg.click("#docs li:nth-child(2) .d"); await pg.wait_for_timeout(900)
        confere("fórmulas em MathML", await pg.locator("#art math").count() == 2 and "R$ 10" in await pg.inner_text("#art"))
        await pg.click("#docs li:nth-child(1) .d"); await pg.wait_for_timeout(900)
        await pg.click(".dia"); await pg.wait_for_timeout(200)
        confere("diagrama ampliado", await pg.is_visible("#zv") and await pg.locator("#zvb svg").count() == 1)
        await pg.keyboard.press("Escape")
        await pg.click("#present"); await pg.wait_for_timeout(300); await pg.keyboard.press("ArrowRight")
        confere("apresentação com uma tela por seção", (await pg.inner_text("#shc")).startswith("2 / ") and "Resumo" in await pg.inner_text("#shs h1"))
        await pg.keyboard.press("Escape")
        confere("sai da apresentação", not await pg.is_visible("#show"))
        await pg.click("[data-view=map]"); await pg.click('[data-lv="2"]'); await pg.click('g[aria-label="Riscos"]')
        await pg.click("#pren"); await pg.fill("#pin", "Riscos e cuidados"); await pg.keyboard.press("Enter"); await pg.wait_for_timeout(300)
        confere("renomeia pelo mapa", "## Riscos e cuidados" in await pg.input_value("#src"))
        await pg.click('g[aria-label="Riscos e cuidados"]'); await pg.click("#pup"); await pg.wait_for_timeout(300)
        t = await pg.input_value("#src")
        confere("move pelo mapa", t.index("## Riscos e cuidados") < t.index("## O que falta fazer"))
        await pg.click("[data-view=read]"); await pg.click("#compare"); await pg.wait_for_timeout(300)
        await pg.select_option("#cmsel", label="teste-de-formatos.md"); await pg.wait_for_timeout(300)
        confere("compara dois documentos", await pg.locator("#cmb .ad").count() > 10 and "Seções novas" in await pg.inner_text("#cms"))
        await pg.keyboard.press("Escape")
        await pg.click("[data-view=raw]"); await pg.click("#undoEd"); await pg.click("[data-view=read]")

        # grupos
        ps = await abrir(nav, sp)
        await ps.click("#varq"); await ps.wait_for_timeout(500); await ps.click("[data-al=overview]"); await ps.wait_for_timeout(300)
        confere("visão geral junta os grupos", await ps.locator("#ag g[data-a][aria-label$=Grupo]").count() == 3)
        await ps.click('#ag g[aria-label^="Backend de serviços"]'); await ps.click("#apgo"); await ps.wait_for_timeout(300)
        confere("abre um grupo", await ps.locator('#ag g[aria-label^="Serviço de contas"]').count() == 1)
        await ps.click("[data-al=all]")
        confere("componente descontinuado marcado", await ps.locator("#ag g[aria-label*=descontinuado]").count() == 1)
        await ps.close()

        # exportação, fora do Claude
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
                confere(f"exporta {f} do documento {doc}", b.startswith(inicio) and len(b) > 400 and (f != "docx" or zipfile.ZipFile(arq).testzip() is None))
                if await pg.is_visible("#exNo"):
                    await pg.click("#exNo")

        # segurança
        await pg.set_input_files("#file", str(corrido)); await pg.wait_for_timeout(700)
        confere("código dentro do .md não executa", await pg.evaluate("window.INVADIU") is None)
        confere("sem Claude, o botão de resumir não aparece", not await pg.is_visible("#sumGo"))

        # com Claude
        pg = await abrir(nav, html, claude=True)
        await pg.set_input_files("#file", str(corrido)); await pg.wait_for_timeout(400)
        await pg.click("#sumGo"); await pg.wait_for_timeout(400)
        confere("só vira link a citação que existe", await pg.locator("#sumB a").count() == 1)
        await pg.click("[data-view=map]"); await pg.click("#aimap"); await pg.wait_for_timeout(400)
        confere("mapa montado pelo Claude", await pg.locator("g[data-n]").count() == 5)
        await pg.click("#varq"); await pg.click("#aigo"); await pg.wait_for_timeout(500)
        await pg.click("[data-view=read]"); await pg.fill("#askQ", "Como cresce?"); await pg.press("#askQ", "Enter"); await pg.wait_for_timeout(400)
        confere("pergunta ao documento com trecho conferido", await pg.locator("#askL a").count() == 1 and "Como cresce?" in await pg.inner_text("#askL"))
        await pg.reload(); await pg.wait_for_timeout(700)
        confere("resposta fica guardada", "rápido" in await pg.inner_text("#askL"))
        await pg.click("#varq"); await pg.wait_for_timeout(200)
        confere("Claude monta o sistema e o inventado sai", await pg.locator("#ag g[data-a]").count() == 2 and "1 componente foi descartado" in await pg.inner_text("#anote"))

        # comparar o sistema entre versões
        v1, v2 = tmp / "v1.md", tmp / "v2.md"
        v1.write_text(compose.read_text("utf-8"), "utf-8")
        v2.write_text("# Local\n\n```yaml\nservices:\n  api:\n    build: .\n    depends_on: [db, fila]\n  db:\n    image: postgres:17\n  fila:\n    image: rabbitmq:3\n```\n", "utf-8")
        pc = await abrir(nav, html)
        await pc.set_input_files("#file", str(v1)); await pc.wait_for_timeout(300); await pc.set_input_files("#file", str(v2)); await pc.wait_for_timeout(400)
        await pc.click("#compare"); await pc.select_option("#cmsel", label="v1.md"); await pc.click("[data-cm=sys]"); await pc.wait_for_timeout(300)
        lado = await pc.inner_text("#cms")
        confere("compara o diagrama entre versões", "fila" in lado.split("Componentes removidos")[0] and "cache" in lado.split("Componentes removidos")[1] and "postgres:16 → postgres:17" in lado
                 and await pc.locator("#cmd svg").count() == 1)
        await pc.close()

        # em inglês
        pe = await abrir(nav, html, idioma="en-US")
        confere("interface em inglês quando o navegador está em inglês", await pe.inner_text("[data-view=read]") == "Read" and "words" in await pe.inner_text("#info")
                 and await pe.get_attribute("#q", "placeholder") == "Search the text")
        confere("o documento não é traduzido", "agendamento" in await pe.inner_text("#ttl"))
        await pe.click("#langB"); await pe.wait_for_timeout(900)
        confere("botão troca para português", await pe.inner_text("[data-view=read]") == "Leitura")
        await pe.close()

        # celular
        pg = await abrir(nav, html, largura=390)
        confere("cabe no celular", await pg.evaluate("document.documentElement.scrollWidth") == 390)
        confere(f"nenhum acesso à internet {pedidos[:2] or ''}", not pedidos)
        await nav.close()
    print("\nTudo certo." if not falhas else f"\n{falhas} falha(s).")
    sys.exit(bool(falhas))


asyncio.run(main())
