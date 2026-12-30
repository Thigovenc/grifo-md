#!/usr/bin/env python3
"""Rebuilds every screenshot and GIF in docs/images from the English examples.

    pip install playwright && playwright install chromium   # and ffmpeg on the PATH
    python3 tools/record_images.py

It builds docs/index.html first, then opens it in a headless browser with an English
interface. Claude's answers in the "Ask" screenshot are simulated.
"""
import asyncio, json, re, shutil, subprocess, sys, tempfile
from pathlib import Path
from playwright.async_api import async_playwright

ROOT = Path(__file__).resolve().parent.parent
EX, IMG = ROOT / "examples", ROOT / "docs" / "images"
BUILD = [sys.executable, str(ROOT / "skill/grifo/scripts/build.py")]
TMP = Path(tempfile.mkdtemp())
SITE = ROOT / "docs" / "index.html"
# documents in docs/index.html, in order
NUBANK, SPOTIFY, WIKIPEDIA, FASTAPI, COFFEE, ORDERS, LAUNCH = range(1, 8)

ASK = """
const sample = async (p, o = {}) => {
  const t = 'No. The app downloads the audio straight from the CDNs, without going through the backend. [see in text](<#trecho=It comes from the CDNs, without going through the backend>)\\n\\n'
    + 'The backend only sends the track data: metadata, permissions and where the file is. [see in text](<#trecho=metadata, permissions and where the file is>) '
    + 'The key to decrypt the audio also comes from it. [see in text](<#trecho=The key to decrypt the audio comes through an authenticated flow>)';
  o.onText?.({text: t}); return {text: t, truncated: false};
};
sample.json = async () => ({nodes: []});
window.claude = {use: async n => n === 'sample' ? sample : null}"""

CARD = """<!doctype html><html><head><meta charset="utf-8"><style>
@font-face{font-family:Figtree;src:url(FONTS/figtree.woff2);font-weight:300 900}
@font-face{font-family:JB;src:url(FONTS/jetbrains-mono.woff2)}
@font-face{font-family:Hand;src:url(FONTS/virgil.woff2)}
body{margin:0;width:1280px;height:800px;background:#f4f4f2;font-family:Figtree;color:#17171c;display:flex;align-items:center;justify-content:center}
.w{width:1040px}.tag{display:inline-block;background:#17171c;color:#fff;border-radius:999px;padding:8px 18px;font-weight:700;font-size:20px;letter-spacing:.02em}
h1{font-size:64px;line-height:1.05;margin:26px 0 12px;letter-spacing:-.02em}h1 span{font-family:Hand;font-weight:400;color:#2f5bd3}
p.s{font-size:26px;color:#62626c;margin:0 0 36px}
.ask{background:#fff;border-radius:22px;padding:26px 30px;font-size:30px;box-shadow:0 8px 30px #0001;display:flex;gap:18px;align-items:center}
.ask b{font-weight:600}.who{width:46px;height:46px;border-radius:50%;background:#17171c;color:#fff;display:flex;align-items:center;justify-content:center;font-size:20px;font-weight:800;flex:none}
ol{list-style:none;padding:0;margin:34px 0 0;display:grid;grid-template-columns:1fr 1fr;gap:14px 30px}
li{font-size:24px;display:flex;gap:14px;align-items:baseline;opacity:.18}li.on{opacity:1}
li i{font-style:normal;font-family:Hand;color:#2f5bd3;font-size:28px;width:28px}
pre{background:#17171c;color:#e4e4ea;border-radius:18px;padding:24px 28px;font:20px/1.6 JB;margin:30px 0 0;white-space:pre-wrap}pre .ok{color:#69db7c}pre .c{color:#8fb0ff}
</style></head><body><div class="w" id="w"></div></body></html>"""


def run(*args):
    subprocess.run(args, check=True, stdout=subprocess.DEVNULL)


def variants():
    """Second versions of two examples, for the compare screenshots."""
    sp = (EX / "how-spotify-works.md").read_text("utf-8")
    sp2 = sp.replace("| Production deploys per day | about 3,000 | DockerCon, 2023 |", "| Production deploys per day | about 4,000 | Spotify Engineering, 2024 |")
    sp2 = sp2.replace("- **Kubernetes on GKE:** about 40 multi-tenant GKE clusters run the backend and web services. Some services still run on Helios, the old orchestrator.",
                      "- **Kubernetes on GKE:** about 40 multi-tenant GKE clusters run all backend and web services. The migration from Helios is finished.")
    sp2 = sp2.replace("### Storage", "### Search\n\n- **Search service:** answers searches for tracks, artists and podcasts from its own index.\n\n### Storage")
    v = TMP / "how-spotify-works-v2.md"; v.write_text(sp2, "utf-8")
    od = (EX / "order-platform.md").read_text("utf-8")
    od2 = od.replace("- **Payment service (Go):** charges the customer through Stripe and returns the status.",
                     "- **Payment service (Go):** charges the customer through our own acquirer and returns the status.\n- **Fraud service (Python):** scores each payment before it is charged.")
    od2 = od2.replace("- **Redis:** stores sessions and the catalog cache.\n", "")
    o = TMP / "order-platform-v2.md"; o.write_text(od2, "utf-8")
    a = json.loads((EX / "order-platform.architecture.json").read_text("utf-8"))
    a["nodes"] = [n for n in a["nodes"] if n["id"] not in ("redis", "stripe")]
    for n in a["nodes"]:
        if n["id"] == "pagamentos":
            n["desc"], n["trecho"], n["tech"] = "Charges through our own acquirer.", "charges the customer through our own acquirer", "Go"
        if n["id"] == "adquirente":
            n.pop("status", None); n["tech"] = ""; n["trecho"] = "charges the customer through our own acquirer"
    a["nodes"].append({"id": "fraude", "name": "Fraud service", "type": "service", "tech": "Python", "desc": "Scores each payment.", "trecho": "scores each payment before it is charged"})
    a["edges"] = [e for e in a["edges"] if "redis" not in (e["from"], e["to"]) and "stripe" not in (e["from"], e["to"])] + [{"from": "pagamentos", "to": "fraude", "label": "score"}]
    a["notes"] = [t for t in a["notes"] if t["near"] not in ("stripe",)]
    for f in a["flows"]:
        f["steps"] = [s for s in f["steps"] if "stripe" not in (s["from"], s["to"])]
    j = TMP / "order-platform-v2.json"; j.write_text(json.dumps(a), "utf-8")
    run(*BUILD, str(EX / "order-platform.md"), str(o), "-o", str(TMP / "compare-system.html"), "--lang", "en",
        "--architecture", str(EX / "order-platform.architecture.json"), "--architecture", f"order-platform-v2.md={j}")
    run(*BUILD, str(EX / "how-spotify-works.md"), str(v), "-o", str(TMP / "compare.html"), "--lang", "en")
    run(*BUILD, str(ROOT / "tests/fixtures/como-funciona-o-spotify.md"), "-o", str(TMP / "pt.html"), "--lang", "pt",
        "--architecture", str(ROOT / "tests/fixtures/como-funciona-o-spotify.arquitetura.json"))


class Gif:
    def __init__(self, name):
        self.name, self.dir, self.dur = name, TMP / name, []
        self.dir.mkdir()

    async def snap(self, pg, ms):
        await pg.screenshot(path=str(self.dir / f"{len(self.dur):04d}.png"))
        self.dur.append(ms)

    async def hold(self, pg, total, step=160):
        for _ in range(max(1, total // step)):
            await self.snap(pg, step)
            await pg.wait_for_timeout(max(0, step - 70))

    def save(self):
        lst = self.dir / "list.txt"
        lst.write_text("".join(f"file '{i:04d}.png'\nduration {d / 1000}\n" for i, d in enumerate(self.dur)) + f"file '{len(self.dur) - 1:04d}.png'\n")
        out = IMG / self.name
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", str(lst), "-vf",
                        "scale=960:-1:flags=lanczos,split[a][b];[a]palettegen=stats_mode=diff:max_colors=128[p];[b][p]paletteuse=dither=bayer:bayer_scale=5:diff_mode=rectangle",
                        "-loop", "0", str(out)], check=True)
        print(f"{self.name}: {len(self.dur)} frames, {sum(self.dur) / 1000:.0f} s, {out.stat().st_size // 1024} KB")


async def main():
    run("sh", str(ROOT / "tools/build_site.sh"))
    variants()
    async with async_playwright() as p:
        nav = await p.chromium.launch()

        async def page(path=SITE, w=1280, h=800, scale=1.5, claude=False, scheme="light", locale="en-US"):
            ctx = await nav.new_context(viewport={"width": w, "height": h}, device_scale_factor=scale, locale=locale,
                                        color_scheme=scheme, accept_downloads=True)
            if claude:
                await ctx.add_init_script(ASK)
            pg = await ctx.new_page()
            pg.on("pageerror", lambda e: print("page error:", e))
            await pg.goto(Path(path).as_uri()); await pg.wait_for_selector("#art section"); await pg.wait_for_timeout(800)
            return pg

        async def doc(pg, n):
            await pg.click(f"#docs li:nth-child({n}) .d"); await pg.wait_for_timeout(500)

        async def shot(pg, name):
            await pg.wait_for_timeout(300); await pg.screenshot(path=str(IMG / name)); print(name)

        # reading
        pg = await page()
        await shot(pg, "reading.png")
        await pg.locator("#sumB a").nth(3).click(); await pg.wait_for_timeout(600)
        await shot(pg, "see-in-text.png")
        await pg.click("#export"); await shot(pg, "export.png"); await pg.click("#exNo")
        await pg.click("#varq"); await pg.wait_for_timeout(800); await pg.click("[data-al=overview]")
        await shot(pg, "explore-nubank.png")
        await pg.click("[data-al=all]"); await pg.click("[data-view=read]")
        await doc(pg, SPOTIFY); await pg.click("#varq"); await pg.wait_for_timeout(800)
        await pg.click("[data-al=overview]"); await shot(pg, "overview.png")
        await pg.click("[data-al=all]"); await pg.wait_for_timeout(500)
        async with pg.expect_download() as d:
            await pg.click("#apng")
        await (await d.value).save_as(str(IMG / "spotify-system.png")); print("spotify-system.png")
        await pg.click('#ag g[aria-label^="Microservices"]'); await shot(pg, "system-detail.png"); await pg.click("#acl")
        await doc(pg, FASTAPI); await pg.click("#varq"); await pg.wait_for_timeout(800); await shot(pg, "explore-system.png")
        await doc(pg, ORDERS); await pg.click("#varq"); await pg.wait_for_timeout(700)
        await pg.click("#aflow"); await pg.click("#fnext"); await pg.click("#fnext"); await shot(pg, "flow.png"); await pg.click("#fclose")
        await pg.click("[data-am=data]"); await pg.wait_for_timeout(500); await shot(pg, "data.png"); await pg.click("[data-am=sys]")
        await pg.click("[data-view=read]")
        await doc(pg, COFFEE); await pg.click("[data-view=map]"); await pg.click('[data-lv="2"]'); await pg.wait_for_timeout(800); await shot(pg, "explore-map.png")
        await pg.click('[data-lv="99"]')
        await doc(pg, LAUNCH); await pg.wait_for_timeout(500); await shot(pg, "map.png"); await pg.click("[data-view=read]")
        await pg.evaluate("""() => { const art = document.querySelector('#art'), w = document.createTreeWalker(art, 4); let a, b;
          while (w.nextNode()) { const t = w.currentNode.data; if (!a && t.includes('salons with 2')) a = [w.currentNode, t.indexOf('salons with 2')];
            if (t.includes('under a minute')) { b = [w.currentNode, t.indexOf('under a minute') + 14]; break; } }
          const r = document.createRange(); r.setStart(...a); r.setEnd(...b); a[0].parentElement.scrollIntoView({block: 'center'});
          getSelection().removeAllRanges(); getSelection().addRange(r); document.dispatchEvent(new Event('selectionchange')); }""")
        await pg.mouse.up(); await pg.wait_for_timeout(400)
        await pg.click("#pop >> text=Add note"); await pg.fill("#note", "Check with sales"); await shot(pg, "highlights.png")
        await pg.click("#pop >> text=Done")
        await pg.click("#present"); await pg.wait_for_timeout(300)
        for _ in range(3):
            await pg.keyboard.press("ArrowRight")
        await shot(pg, "present.png"); await pg.keyboard.press("Escape")
        await pg.context.close()

        pa = await page(claude=True)
        await doc(pa, SPOTIFY)
        await pa.fill("#askQ", "Does the audio go through the backend?"); await pa.press("#askQ", "Enter"); await pa.wait_for_timeout(700)
        await pa.evaluate("document.getElementById('ask').scrollIntoView({block: 'center'})"); await shot(pa, "ask.png")
        await pa.context.close()

        pc = await page(TMP / "compare.html")
        await doc(pc, 2); await pc.click("#compare"); await pc.wait_for_timeout(300)
        await pc.select_option("#cmsel", label="how-spotify-works.md"); await pc.wait_for_timeout(400)
        await pc.locator("#cmb .ad").first.scroll_into_view_if_needed(); await shot(pc, "compare.png")
        await pc.context.close()
        pc = await page(TMP / "compare-system.html")
        await doc(pc, 2); await pc.click("#compare"); await pc.wait_for_timeout(300)
        await pc.select_option("#cmsel", label="order-platform.md"); await pc.click("[data-cm=sys]"); await pc.wait_for_timeout(500)
        await shot(pc, "compare-system.png")
        await pc.context.close()

        pd = await page(scheme="dark")
        await pd.click("#varq"); await pd.wait_for_timeout(900); await shot(pd, "dark-theme.png")
        await pd.context.close()
        pt = await page(TMP / "pt.html", locale="pt-BR")
        await pt.click("#varq"); await pt.wait_for_timeout(800); await pt.click("#aflow"); await pt.click("#fnext"); await pt.click("#fnext")
        await shot(pt, "portuguese.png")
        await pt.context.close()
        pm = await page(w=390, h=820, scale=2)
        await pm.click("#varq"); await pm.wait_for_timeout(900); await shot(pm, "phone.png")
        await pm.context.close()

        # explore.gif: the request, the method, the check, then the report in Grifo
        g = Gif("explore.gif")
        card = TMP / "card.html"; card.write_text(CARD.replace("FONTS", (ROOT / "skill/grifo/assets/screen-fonts").as_uri()), "utf-8")
        c = await (await nav.new_context(viewport={"width": 1280, "height": 800})).new_page()
        await c.goto(card.as_uri()); await c.wait_for_timeout(400)
        put = lambda h: c.evaluate("h => document.getElementById('w').innerHTML = h", h)
        await put('<span class="tag">NEW IN GRIFO</span><h1>Now it also <span>explores</span>.</h1>'
                  '<p class="s">You ask, it researches and writes the Markdown. Then, if you want, it opens it in Grifo.</p>'
                  '<div class="ask"><div class="who">YOU</div><div><b>“Explore how Nubank works inside and show me in Grifo”</b></div></div>')
        await c.wait_for_timeout(300); await g.snap(c, 3200)
        steps = ["Questions from several points of view", "Engineering blog, talks, job posts, filings", "From broad to narrow",
                 "Outline before writing", "Conclusion first, a source on every claim", "Inferences marked, open questions listed"]
        for k in range(len(steps) + 1):
            await put('<span class="tag">THE METHOD</span><h1>How it <span>explores</span></h1><ol>'
                      + "".join(f'<li class="{"on" if i < k else ""}"><i>{i + 1}</i>{s}</li>' for i, s in enumerate(steps)) + "</ol>")
            await c.wait_for_timeout(80); await g.snap(c, 700 if k < len(steps) else 1800)
        res = subprocess.run([sys.executable, str(ROOT / "skill/grifo/scripts/check.py"), str(EX / "explore-nubank.md")], capture_output=True, text=True).stdout.strip().splitlines()
        first = re.sub(r", (\d+ tables)", r",\n\1", res[0])
        await put('<span class="tag">BEFORE DELIVERING</span><h1>It <span>checks</span> its own report</h1>'
                  f'<pre><span class="c">$ python3 scripts/check.py explore-nubank.md</span>\n{first}\n<span class="ok">{res[-1]}</span></pre>'
                  '<p class="s" style="margin-top:28px">Summary on top, sources, open questions and no loose “probably”.</p>')
        await c.wait_for_timeout(200); await g.snap(c, 2800)
        await c.context.close()
        r = await page(scale=1)
        await r.click("[data-view=raw]"); await r.wait_for_timeout(300)
        for y in (0, 700, 1500):
            await r.evaluate(f"document.getElementById('src').scrollTop = {y}"); await r.wait_for_timeout(80); await g.snap(r, 900)
        await r.click("[data-view=read]"); await r.wait_for_timeout(400); await g.snap(r, 2200)
        await r.locator("#sumB a").nth(3).click(); await r.wait_for_timeout(600); await g.snap(r, 2200)
        await r.click("[data-view=map]"); await r.click('[data-lv="2"]'); await r.wait_for_timeout(800); await g.snap(r, 2200)
        await r.click("#varq"); await r.wait_for_timeout(800); await r.click("[data-al=overview]"); await r.wait_for_timeout(600); await g.snap(r, 2200)
        await r.click("[data-al=all]"); await r.wait_for_timeout(300); await r.click("#aflow"); await r.wait_for_timeout(300)
        for _ in range(5):
            await g.hold(r, 800); await r.click("#fnext"); await r.wait_for_timeout(120)
        await g.hold(r, 1300)
        await r.context.close()
        g.save()

        # reader.gif: what the reading page does with a system document
        g = Gif("reader.gif")
        r = await page(scale=1)
        await doc(r, SPOTIFY); await g.snap(r, 1400)
        await r.click("#varq"); await r.wait_for_timeout(900); await r.click("[data-al=overview]"); await r.wait_for_timeout(500); await g.snap(r, 1800)
        await r.click('#ag g[aria-label^="Service backend"]'); await r.wait_for_timeout(300); await g.snap(r, 1100)
        await r.click("#apgo"); await r.wait_for_timeout(500); await g.snap(r, 1600)
        await r.click("[data-view=read]"); await doc(r, ORDERS); await r.click("#varq"); await r.wait_for_timeout(800); await g.snap(r, 1300)
        await r.click("#aflow"); await r.wait_for_timeout(300)
        for _ in range(5):
            await g.hold(r, 1300); await r.click("#fnext"); await r.wait_for_timeout(100)
        await g.hold(r, 1100)
        await r.click("#fseq"); await r.wait_for_timeout(500); await g.hold(r, 2000)
        await r.click("#fclose"); await r.wait_for_timeout(200)
        await r.click("[data-am=data]"); await r.wait_for_timeout(600); await g.snap(r, 1500)
        await r.click('#ag g[data-t2][aria-label$=" orders"]'); await r.wait_for_timeout(400); await g.snap(r, 1900)
        await r.click("#acl"); await r.click("[data-am=sys]"); await r.click("[data-view=read]"); await doc(r, LAUNCH)
        await r.click("#present"); await r.wait_for_timeout(500); await g.snap(r, 1400)
        for _ in range(4):
            await r.keyboard.press("ArrowRight"); await r.wait_for_timeout(250)
        await g.snap(r, 2000)
        await r.context.close()
        g.save()
        await nav.close()
    shutil.rmtree(TMP)


asyncio.run(main())
