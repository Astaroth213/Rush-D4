# Planos de Guerra e filtros de saque do guia (Sorc S16)
import asyncio,http.server,threading,functools
from playwright.async_api import async_playwright
def serve():
  class Q(http.server.SimpleHTTPRequestHandler):
    def log_message(self,*a):pass
  s=http.server.ThreadingHTTPServer(('127.0.0.1',8790),functools.partial(Q,directory='/home/claude/rush-d4'));threading.Thread(target=s.serve_forever,daemon=True).start()
async def main():
  serve()
  async with async_playwright() as p:
    b=await p.chromium.launch(executable_path="/usr/bin/google-chrome",args=["--no-sandbox"])
    ctx=await b.new_context(viewport={"width":1366,"height":900},permissions=["clipboard-read","clipboard-write"])
    pg=await ctx.new_page();err=[];pg.on("pageerror",lambda e:err.append(str(e)))
    raw=open('/home/claude/rush-d4/testes/fixture_s16_sorc.json').read()
    await pg.route("**/mx",lambda r:r.fulfill(body=raw,content_type="application/json"))
    await pg.goto("http://127.0.0.1:8790/index.html");await pg.wait_for_timeout(600)
    await pg.evaluate("""async()=>{const raw=await (await fetch('/mx')).json();const b=normaliseMaxroll(raw,'https://maxroll.gg/d4/planner/4v2jkg03#1');S.builds=[b];S.active=b.id;save()}""")
    await pg.evaluate("render()");await pg.select_option("#followSel","2")
    await pg.click("nav [data-v=farm]");await pg.wait_for_timeout(300);await pg.click("[data-gfaba=planos]");await pg.wait_for_timeout(200);await pg.click("[data-gfplsub=guia]");await pg.wait_for_timeout(300)
    cards=await pg.eval_on_selector_all(".plcard","e=>e.map(x=>x.innerText.split('\\n').slice(0,6).join(' | '))")
    for c in cards: print("PLANO:",c[:220])
    await pg.click(".plcard input[type=checkbox]");await pg.wait_for_timeout(200);print("feito:",(await pg.inner_text(".plcard")).split("\n")[2])
    await pg.screenshot(path="/tmp/pl.png")
    await pg.click("nav [data-v=filtros]");await pg.wait_for_timeout(300)
    print("FILTROS:",(await pg.inner_text("section:has(> h3)")).replace("\n"," | ")[:300])
    await pg.click("[data-filtro='0']");await pg.wait_for_timeout(200)
    cb=await pg.evaluate("navigator.clipboard.readText()");print("copiado:",cb[:30],len(cb))
    await pg.click("details:has-text('regras do filtro') summary");print("REGRAS:",(await pg.inner_text("details:has-text('regras do filtro')")).replace("\n"," ")[:300])
    print("errors",err);await b.close()
asyncio.run(main())
