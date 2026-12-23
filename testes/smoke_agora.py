# Agora, busca, menu recolhido, Ajustes e ligação Itens x Craft
import asyncio,http.server,threading,functools
from playwright.async_api import async_playwright
def serve():
  class Q(http.server.SimpleHTTPRequestHandler):
    def log_message(self,*a):pass
  s=http.server.ThreadingHTTPServer(('127.0.0.1',8799),functools.partial(Q,directory='/home/claude/rush-d4'));threading.Thread(target=s.serve_forever,daemon=True).start()
async def main():
  serve()
  async with async_playwright() as p:
    b=await p.chromium.launch(executable_path="/usr/bin/google-chrome",args=["--no-sandbox"])
    ctx=await b.new_context(viewport={"width":1366,"height":900},accept_downloads=True);pg=await ctx.new_page();err=[];pg.on("pageerror",lambda e:err.append(str(e)))
    await pg.goto("http://127.0.0.1:8799/index.html");await pg.wait_for_timeout(600)
    print("SEM BUILD abre:",(await pg.inner_text("#main"))[:60].replace("\n"," | "))
    raw=open('/home/claude/rush-d4/testes/fixture_s16_sorc.json').read()
    await pg.route("**/mx",lambda r:r.fulfill(body=raw,content_type="application/json"))
    await pg.evaluate("""async()=>{const raw=await (await fetch('/mx')).json();const b=normaliseMaxroll(raw,'https://maxroll.gg/d4/planner/4v2jkg03#1');S.builds=[b];S.active=b.id;S.view='agora';save();await render()}""")
    print("AGORA:",(await pg.inner_text("#main")).replace("\n"," | ")[:700])
    await pg.screenshot(path="/tmp/ag1.png")
    # marca um item e vê Craft ligado
    await pg.click("nav [data-v=itens]");await pg.wait_for_timeout(300);await pg.click("tbody input[type=checkbox]");await pg.wait_for_timeout(300)
    print("ITENS botão craft:",await pg.inner_text("tbody tr:first-child [data-go=craft]"))
    await pg.click("tbody tr:first-child [data-go=craft]");await pg.wait_for_timeout(300);print("CRAFT item:",await pg.inner_text(".cfit.sel"))
    await pg.click("nav [data-v=agora]");await pg.wait_for_timeout(300);print("AGORA itens:",await pg.inner_text(".agp"))
    # busca
    await pg.keyboard.press("Control+K");await pg.keyboard.type("andar");await pg.wait_for_timeout(300)
    print("BUSCA:",(await pg.inner_text("#buscaRes")).replace("\n"," | ")[:300])
    await pg.keyboard.press("Enter");await pg.wait_for_timeout(300);print("foi para:",await pg.evaluate("S.view"))
    await pg.fill("#busca","cubo");await pg.wait_for_timeout(200);await pg.click("[data-bres='0']");await pg.wait_for_timeout(300);print("cubo ->",await pg.evaluate("S.view+' '+cfS().aba"))
    # Ajustes
    await pg.click("nav [data-v=cfg]");await pg.wait_for_timeout(300);await pg.click("[data-fs='1.2']");await pg.wait_for_timeout(200);print("zoom:",await pg.evaluate("document.body.style.zoom"))
    async with pg.expect_download() as d:
      await pg.click("#expProg")
    dl=await d.value;print("export:",dl.suggested_filename)
    await pg.click("[data-fs='1']");await pg.screenshot(path="/tmp/ag_cfg.png")
    await pg.click("#navMini");await pg.wait_for_timeout(200);await pg.screenshot(path="/tmp/ag_mini.png");await pg.click("#navMini")
    await ctx.close()
    ctx=await b.new_context(viewport={"width":1000,"height":760});pg=await ctx.new_page();await pg.goto("http://127.0.0.1:8799/index.html");await pg.wait_for_timeout(600)
    await pg.evaluate("""async()=>{const raw=await (await fetch('/mx')).json();}""") if False else None
    await pg.screenshot(path="/tmp/ag_1000.png")
    print("errors",err);await b.close()
asyncio.run(main())
