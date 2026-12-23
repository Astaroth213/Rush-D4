# Craft (item por item e Como craftar) + melhorias 1 a 5 (Codex, ⓘ, Itens, copiar, novidades)
import asyncio,http.server,threading,functools
from playwright.async_api import async_playwright
def serve():
  class Q(http.server.SimpleHTTPRequestHandler):
    def log_message(self,*a):pass
  s=http.server.ThreadingHTTPServer(('127.0.0.1',8798),functools.partial(Q,directory='/home/claude/rush-d4'));threading.Thread(target=s.serve_forever,daemon=True).start()
async def main():
  serve()
  async with async_playwright() as p:
    b=await p.chromium.launch(executable_path="/usr/bin/google-chrome",args=["--no-sandbox"])
    ctx=await b.new_context(viewport={"width":1366,"height":900});await ctx.grant_permissions(["clipboard-read","clipboard-write"])
    pg=await ctx.new_page();err=[];pg.on("pageerror",lambda e:err.append(str(e)))
    await pg.goto("http://127.0.0.1:8798/index.html");await pg.wait_for_timeout(600)
    raw=open('/home/claude/rush-d4/testes/fixture_s16_sorc.json').read()
    await pg.route("**/mx",lambda r:r.fulfill(body=raw,content_type="application/json"))
    await pg.evaluate("""async()=>{const raw=await (await fetch('/mx')).json();const b=normaliseMaxroll(raw,'https://maxroll.gg/d4/planner/4v2jkg03#1');S.builds=[b];S.active=b.id;save();await render()}""")
    await pg.click("nav [data-v=craft]");await pg.wait_for_timeout(400)
    print("CRAFT:",(await pg.inner_text("#main")).replace("\n"," | ")[:900])
    await pg.screenshot(path="/tmp/cf1.png",full_page=True)
    await pg.click("[data-cfit='2']");await pg.wait_for_timeout(200)
    print("ITEM 3:",(await pg.inner_text(".cfpassos")).replace("\n"," | ")[:700])
    await pg.click(".cfpasso input");await pg.wait_for_timeout(200);print("contagem:",await pg.inner_text(".cfit.sel .tag"))
    await pg.click("[data-cfaba=como]");await pg.wait_for_timeout(200);await pg.screenshot(path="/tmp/cf2.png",full_page=True)
    await pg.click("nav [data-v=itens]");await pg.wait_for_timeout(300)
    print("ITENS head:",await pg.inner_text("thead"),"| mítica:",await pg.eval_on_selector_all(".tag.mitv","e=>e.length"),"| ⓘ:",await pg.eval_on_selector_all(".gl","e=>e.length"))
    print("CODEX:",(await pg.inner_text("aside.card")).replace("\n"," | ")[-330:])
    await pg.click("#copyNames");await pg.wait_for_timeout(300);print("TOAST:",await pg.inner_text("#toast"))
    await pg.evaluate("LS.set('rd4Novas',{v:PAGE_VER,n:['Teste A','Teste B']});LS.set('rd4NovasVistas','')");await pg.reload();await pg.wait_for_timeout(700)
    print("NOVIDADES:",(await pg.inner_text("#banner")).replace("\n"," | "));await pg.click("[data-novok]");await pg.wait_for_timeout(200);print("depois OK:",repr(await pg.inner_text("#banner")))
    print("errors",err);await b.close()
asyncio.run(main())
