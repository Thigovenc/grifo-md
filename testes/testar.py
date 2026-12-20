#!/usr/bin/env python3
"""Testa o Grifo em um navegador de verdade.

    pip install playwright && playwright install chromium
    python3 testes/testar.py

Toda a internet fica bloqueada, e o teste falha se a página tentar usá-la. As respostas do Claude são simuladas.
"""
import asyncio, subprocess, sys, tempfile, zipfile
from pathlib import Path
from playwright.async_api import async_playwright

RAIZ = Path(__file__).resolve().parent.parent
pedidos = []
CLAUDE = """
const amostra = async (p, o = {}) => {
  const t = p.startsWith('Resuma') ? 'Um **teste**.\\n\\n- Existe. [ver no texto](<#trecho=95% de (teste)>)\\n- Inventado. [ver no texto](<#trecho=isto não existe>)'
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


async def abrir(nav, html, claude=False, largura=1280):
    ctx = await nav.new_context(viewport={"width": largura, "height": 850}, accept_downloads=True,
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
    corrido = tmp / "corrido.md"
    corrido.write_text("<script>window.INVADIU=1</script><img src=x onerror=\"window.INVADIU=1\">\n\n" + "Texto com 95% de (teste) e mais palavras. " * 30 + "\n\nA API grava no banco de dados, publica na fila e o worker lê do cache pelo gateway.", "utf-8")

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
        confere("diagrama do sistema com 13 componentes", await pg.locator("#ag g[data-a]").count() == 13)
        await pg.click('#ag g[aria-label^="Serviço de pedidos"]'); await pg.wait_for_timeout(200)
        confere("painel mostra as ligações", "gRPC" in await pg.inner_text("#apb"))
        await pg.click("#apgo"); await pg.wait_for_timeout(300)
        confere("componente leva ao trecho", await pg.inner_text("mark.src") == "cria pedidos e grava no PostgreSQL")
        await pg.click("#varq"); await pg.click("#amer"); await pg.wait_for_timeout(200)
        mer = await pg.evaluate("navigator.clipboard.readText()")
        confere("copia o diagrama em Mermaid", mer.startswith("```mermaid\nflowchart LR") and "-.->" in mer)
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
        await pg.click("[data-view=read]")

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
        confere("Claude monta o sistema e o inventado sai", await pg.locator("#ag g[data-a]").count() == 2 and "1 componente foi descartado" in await pg.inner_text("#anote"))

        # celular
        pg = await abrir(nav, html, largura=390)
        confere("cabe no celular", await pg.evaluate("document.documentElement.scrollWidth") == 390)
        confere(f"nenhum acesso à internet {pedidos[:2] or ''}", not pedidos)
        await nav.close()
    print("\nTudo certo." if not falhas else f"\n{falhas} falha(s).")
    sys.exit(bool(falhas))


asyncio.run(main())
