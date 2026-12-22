# Guia de Farm: abas, respostas guardadas e recomendação (Sorc S16)
import asyncio,http.server,threading,functools
from playwright.async_api import async_playwright
def serve():
  class Q(http.server.SimpleHTTPRequestHandler):
    def log_message(self,*a):pass
  s=http.server.ThreadingHTTPServer(('127.0.0.1',8791),functools.partial(Q,directory='/home/claude/rush-d4'));threading.Thread(target=s.serve_forever,daemon=True).start()
async def main():
  serve()
  async with async_playwright() as p:
    b=await p.chromium.launch(executable_path="/usr/bin/google-chrome",args=["--no-sandbox"])
    ctx=await b.new_context(viewport={"width":1366,"height":900})
    pg=await ctx.new_page();err=[];pg.on("pageerror",lambda e:err.append(str(e)))
    raw=open('/home/claude/rush-d4/testes/fixture_s16_sorc.json').read()
    await pg.route("**/mx",lambda r:r.fulfill(body=raw,content_type="application/json"))
    await pg.goto("http://127.0.0.1:8791/index.html");await pg.wait_for_timeout(600)
    await pg.evaluate("""async()=>{const raw=await (await fetch('/mx')).json();const b=normaliseMaxroll(raw,'https://maxroll.gg/d4/planner/4v2jkg03#1');S.builds=[b];S.active=b.id;save()}""")
    await pg.evaluate("render()");await pg.select_option("#followSel","2")
    await pg.click("nav [data-v=guiafarm]");await pg.wait_for_timeout(400)
    print("SEM RESPOSTA:",(await pg.inner_text("aside.card")).replace("\n"," | ")[:200])
    await pg.screenshot(path="/tmp/gf0.png",full_page=True)
    await pg.select_option("#tor","10");await pg.wait_for_timeout(150)
    await pg.select_option("#tMaior","30");await pg.wait_for_timeout(150)
    await pg.select_option("#tIni","15");await pg.wait_for_timeout(150)
    await pg.select_option("#meph","facil");await pg.wait_for_timeout(150)
    await pg.fill("[data-gfch=maior]","3");await pg.press("[data-gfch=maior]","Tab");await pg.wait_for_timeout(150)
    print("COM MAIOR:",(await pg.inner_text("aside.card")).replace("\n"," | ")[:260])
    await pg.fill("[data-gfch=crux]","2");await pg.press("[data-gfch=crux]","Tab");await pg.wait_for_timeout(150)
    print("COM CRUX:",(await pg.inner_text("aside.card")).replace("\n"," | ")[:260])
    await pg.screenshot(path="/tmp/gf1.png",full_page=True)
    await pg.reload();await pg.wait_for_timeout(600)
    print("GUARDADO:",await pg.evaluate("JSON.stringify(LS.get('rd4GF'))"))
    print("RESUMO NO PASSO:",(await pg.inner_text(".gfpasso.agora .gfpl")))
    await pg.click(".gfpasso.agora [data-gfdrop]");await pg.wait_for_timeout(250)
    print("PLANOS:",(await pg.inner_text("#main")).replace("\n"," | ")[:900])
    print("marcas guia:",await pg.eval_on_selector_all(".gfc.ok:has-text('guia da build')","e=>e.length"))
    await pg.screenshot(path="/tmp/gf_planos.png",full_page=True)
    for k in ["chaves","gemas","glifos","xp","ouro","runas","unico","mitico","crux"]:
      await pg.click(f"[data-gfdrop={k}]");await pg.wait_for_timeout(120)
      print(k,"nós:",await pg.eval_on_selector_all(".gfpno","e=>e.map(x=>x.querySelector('b').innerText).join(', ')"))
    for aba in ["crux","selo","build"]:
      await pg.click(f"[data-gfaba={aba}]");await pg.wait_for_timeout(250)
      t=await pg.inner_text("#main");print(aba.upper()+":",t.replace("\n"," | ")[:300])
      await pg.screenshot(path=f"/tmp/gf_{aba}.png",full_page=True)
    print("selos ⚠:",await pg.eval_on_selector_all(".gfc.aviso","e=>e.length"),"✔:",await pg.eval_on_selector_all(".gfc.ok","e=>e.length"))
    print("errors",err);await b.close()
asyncio.run(main())
