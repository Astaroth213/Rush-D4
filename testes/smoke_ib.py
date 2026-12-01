# Importação do Infinity Builds pelo código de Habilidades (build Garras do Pavor, Bruxo)
import asyncio,http.server,threading,functools
from playwright.async_api import async_playwright
CODE="Anic7ZXLCsIwEEX_ZdYR2qRJM_kVcSFdSQOKFVwU_12zcNUjBAQf0GVPk5s7kztkloukxsggSa77cz4OoxiZJM3Pz5Sm8ZDzJtggqTVLHBGHnrEi1paxI9yHstoveLSelkeLVqLrWKWLzD3LeKw_6guPiiraoIo22C51jDsrSW9G8knSlv5isdhfdIgXhFdfd1ApD7OAuanT5IMcbbe1PktUIPiBIG1_5PIN838DqUufgxSbMrM4sTiXv1ZRNcSBXWFVQlZY8Ux8H-5udwpUxV8"
def serve():
  class Q(http.server.SimpleHTTPRequestHandler):
    def log_message(self,*a):pass
  s=http.server.ThreadingHTTPServer(('127.0.0.1',8781),functools.partial(Q,directory='/home/claude/rush-d4'));threading.Thread(target=s.serve_forever,daemon=True).start();return s
async def main():
  serve()
  async with async_playwright() as p:
    b=await p.chromium.launch(executable_path="/usr/bin/google-chrome",args=["--no-sandbox"])
    c=await b.new_context(viewport={"width":1440,"height":900})
    pg=await c.new_page();err=[];pg.on("pageerror",lambda e:err.append(str(e)))
    await pg.goto("http://127.0.0.1:8781/index.html");await pg.wait_for_timeout(500)
    await pg.click("nav [data-v=builds]");await pg.click("[data-imptab=ib]");await pg.wait_for_timeout(200)
    await pg.screenshot(path="/tmp/ib_form.png")
    await pg.fill("#ibSk","lixo qualquer");await pg.click("#ibGo");await pg.wait_for_timeout(300);print("erro:",await pg.inner_text("#impMsg"))
    await pg.fill("#ibSk","https://tools.infinitybuilds.gg/pt-BR/skills?s="+CODE+"&mode=embed&brand=0");await pg.click("#ibGo");await pg.wait_for_timeout(900)
    print("tela:",await pg.evaluate("S.view"),"| build:",await pg.evaluate("B().name"),"| classe:",await pg.evaluate("B().cls"))
    print("etapas:",[x.replace("\n"," ") for x in await pg.eval_on_selector_all("button.lvb","e=>e.map(x=>x.innerText)")])
    print("agora:",(await pg.inner_text(".levtree aside:last-child")).replace("\n"," | ")[:260])
    await pg.screenshot(path="/tmp/ib_lev.png")
    n=await pg.eval_on_selector_all("button.lvb","e=>e.length")
    await pg.click(f'button.lvb[data-lstep="{n-1}"]');await pg.wait_for_timeout(300)
    print("última:",(await pg.inner_text(".levtree aside:last-child")).replace("\n"," | ")[:260])
    for v in ["hab","itens","paragon","chefes","farm","builds"]:
      sel=f"nav [data-v={v}]"
      if await pg.query_selector(sel): await pg.click(sel);await pg.wait_for_timeout(300)
    await pg.select_option("#followSel","1");await pg.wait_for_timeout(300)
    await pg.click("nav [data-v=hab]");await pg.wait_for_timeout(300);print("hab aviso:",(await pg.inner_text("main")).replace("\n"," | ")[:200])
    await pg.screenshot(path="/tmp/ib_hab.png")
    await pg.click("nav [data-v=builds]");await pg.wait_for_timeout(200);print("lista:",(await pg.inner_text(".list")).replace("\n"," | ")[:200])
    print("errors",err)
    await b.close()
asyncio.run(main())
