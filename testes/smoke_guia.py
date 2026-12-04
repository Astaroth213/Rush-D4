# Ordem do Paragon (números), notas do guia e barra da build (Sorc S16)
import asyncio,http.server,threading,functools
from playwright.async_api import async_playwright
def serve():
  class Q(http.server.SimpleHTTPRequestHandler):
    def log_message(self,*a):pass
  s=http.server.ThreadingHTTPServer(('127.0.0.1',8789),functools.partial(Q,directory='/home/claude/rush-d4'));threading.Thread(target=s.serve_forever,daemon=True).start()
async def main():
  serve()
  async with async_playwright() as p:
    b=await p.chromium.launch(executable_path="/usr/bin/google-chrome",args=["--no-sandbox"])
    pg=await (await b.new_context(viewport={"width":1366,"height":900})).new_page();err=[];pg.on("pageerror",lambda e:err.append(str(e)))
    raw=open('/home/claude/rush-d4/testes/fixture_s16_sorc.json').read()
    await pg.route("**/mx",lambda r:r.fulfill(body=raw,content_type="application/json"))
    await pg.goto("http://127.0.0.1:8789/index.html");await pg.wait_for_timeout(600)
    await pg.evaluate("""async()=>{const raw=await (await fetch('/mx')).json();const b=normaliseMaxroll(raw,'https://maxroll.gg/d4/planner/4v2jkg03#1');S.builds=[b];S.active=b.id;save()}""")
    await pg.evaluate("render()");await pg.select_option("#followSel","2")
    await pg.click("nav [data-v=hab]");await pg.wait_for_timeout(400)
    print("BARRA:",(await pg.inner_text(".barcard")).replace("\n"," | "))
    print("NOTA HAB:",(await pg.inner_text("details.nota")).replace("\n"," | ")[:400])
    await pg.screenshot(path="/tmp/g_hab.png")
    await pg.click("nav [data-v=itens]");await pg.wait_for_timeout(300)
    print("NOTA ITENS:",(await pg.inner_text("details.nota")).replace("\n"," | ")[:600])
    await pg.screenshot(path="/tmp/g_itens.png")
    await pg.click("nav [data-v=par]");await pg.wait_for_timeout(300)
    print("LISTA:",(await pg.inner_text(".pglist")).replace("\n"," | ")[:400]);print("marcos no desenho:",await pg.eval_on_selector_all(".pgmk","e=>e.map(x=>x.textContent)"))
    c=await pg.query_selector('.pgn[data-pc="243"]');await c.hover();await pg.wait_for_timeout(150);print("TIP:",(await pg.inner_text(".pgwrap .tip")).replace("\n"," | ")[:200])
    await pg.click("details.nota summary");await pg.wait_for_timeout(100);print("nota salva fechada:",await pg.evaluate("LS.get('rd4Nota',{})"))
    await pg.screenshot(path="/tmp/g_par.png")
    print("errors",err);await b.close()
asyncio.run(main())
