# Infinity Builds: Habilidades + Equipamento + Paragon com os códigos reais do usuário
import asyncio,http.server,threading,functools,json
from playwright.async_api import async_playwright
R=json.load(open('/home/claude/rush-d4/testes/fixture_ib_codes.json'));SK=json.load(open('/home/claude/rush-d4/testes/fixture_ib_sinteticos.json'))["pCode"]
def serve():
  class Q(http.server.SimpleHTTPRequestHandler):
    def log_message(self,*a):pass
  s=http.server.ThreadingHTTPServer(('127.0.0.1',8783),functools.partial(Q,directory='/home/claude/rush-d4'));threading.Thread(target=s.serve_forever,daemon=True).start()
async def main():
  serve()
  async with async_playwright() as p:
    b=await p.chromium.launch(executable_path="/usr/bin/google-chrome",args=["--no-sandbox"])
    pg=await (await b.new_context(viewport={"width":1440,"height":900})).new_page();err=[];pg.on("pageerror",lambda e:err.append(str(e)))
    await pg.goto("http://127.0.0.1:8783/index.html");await pg.wait_for_timeout(500)
    await pg.click("nav [data-v=builds]");await pg.click("[data-imptab=ib]")
    await pg.fill("#ibSk",R["G"]);await pg.click("#ibGo");await pg.wait_for_timeout(300);print("campo errado:",await pg.inner_text("#impMsg"))
    await pg.fill("#ibSk",SK);await pg.fill("#ibGe",R["G"]);await pg.fill("#ibPa",R["P"]);await pg.click("#ibGo");await pg.wait_for_timeout(1200)
    print("msg:",await pg.inner_text("#impMsg") if await pg.query_selector("#impMsg") else "", "| tela",await pg.evaluate("S.view"))
    await pg.select_option("#followSel","1");await pg.wait_for_timeout(300)
    await pg.click("nav [data-v=itens]");await pg.wait_for_timeout(400)
    for d in await pg.query_selector_all("details"): await d.evaluate("e=>e.open=true")
    print((await pg.inner_text("main")).replace("\n"," | ")[:2200]);await pg.screenshot(path="/tmp/ib_itens.png",full_page=True)
    await pg.click("nav [data-v=par]");await pg.wait_for_timeout(300);print("PARAGON:",(await pg.inner_text("main")).replace("\n"," | ")[-700:]);await pg.screenshot(path="/tmp/ib_par.png")
    await pg.click("nav [data-v=chefes]");await pg.wait_for_timeout(300);print("CHEFES:",(await pg.inner_text("main")).replace("\n"," | ")[:500])
    # só equipamento
    await pg.click("nav [data-v=builds]");await pg.click("[data-imptab=ib]");await pg.fill("#ibGe",R["G"]);await pg.click("#ibGo");await pg.wait_for_timeout(900)
    print("só equip: tela",await pg.evaluate("S.view"),"itens",await pg.evaluate("B().profiles[0].items.length"))
    print("errors",err);await b.close()
asyncio.run(main())
