# Níveis extras dos itens nas habilidades (opção A): Maxroll e Infinity Builds
import asyncio,http.server,threading,functools,json
from playwright.async_api import async_playwright
R=json.load(open('/home/claude/rush-d4/testes/fixture_ib_codes.json'));SK=json.load(open('/home/claude/rush-d4/testes/fixture_ib_sinteticos.json'))["pCode"]
def serve():
  class Q(http.server.SimpleHTTPRequestHandler):
    def log_message(self,*a):pass
  s=http.server.ThreadingHTTPServer(('127.0.0.1',8785),functools.partial(Q,directory='/home/claude/rush-d4'));threading.Thread(target=s.serve_forever,daemon=True).start()
async def main():
  serve()
  async with async_playwright() as p:
    b=await p.chromium.launch(executable_path="/usr/bin/google-chrome",args=["--no-sandbox"])
    pg=await (await b.new_context(viewport={"width":1440,"height":950})).new_page();err=[];pg.on("pageerror",lambda e:err.append(str(e)))
    raw=open('/home/claude/rush-d4/testes/fixture_warlock.json').read()
    await pg.route("**/mx",lambda r:r.fulfill(body=raw,content_type="application/json"))
    await pg.goto("http://127.0.0.1:8785/index.html");await pg.wait_for_timeout(500)
    await pg.evaluate("""async()=>{const raw=await (await fetch('/mx')).json();const b=normaliseMaxroll(raw,'https://maxroll.gg/d4/planner/t#1');S.builds=[b];S.active=b.id;save()}""")
    n=await pg.evaluate("B().profiles.length")
    await pg.evaluate("render()");await pg.click("nav [data-v=hab]");await pg.wait_for_timeout(400)
    await pg.select_option("#followSel",str(n-1));await pg.click("nav [data-v=hab]");await pg.wait_for_timeout(500)
    print("selos:",await pg.eval_on_selector_all(".nvx","e=>e.map(x=>x.textContent)"))
    print("lista:",(await pg.inner_text(".treegrid aside .list")).replace("\n"," | "))
    el=await pg.query_selector(".n.s.on")
    ids=await pg.eval_on_selector_all(".nvxg","e=>e.map(x=>x.previousElementSibling.previousElementSibling.dataset.n||'')")
    c=await pg.query_selector('circle.n.s.on[data-n="'+(await pg.evaluate("Object.keys(rankExtras(treeOf(B()),treePts(endSel(B()).p),endSel(B()).p))[0]"))+'"]')
    await c.hover();await pg.wait_for_timeout(200);print("TIP:",(await pg.inner_text(".treewrap .tip")).replace("\n"," | ")[-300:])
    await pg.screenshot(path="/tmp/rk_on.png")
    await pg.click("#itRk");await pg.wait_for_timeout(300);print("desligado selos:",await pg.eval_on_selector_all(".nvx","e=>e.length"),"| salvo:",await pg.evaluate("LS.get('rd4ItRk',true)"))
    await pg.click("#itRk");await pg.wait_for_timeout(200)
    # IB
    await pg.click("nav [data-v=builds]");await pg.click("[data-imptab=ib]");await pg.fill("#ibSk",SK);await pg.fill("#ibGe",R["G"]);await pg.click("#ibGo");await pg.wait_for_timeout(900)
    await pg.select_option("#followSel","1");await pg.click("nav [data-v=hab]");await pg.wait_for_timeout(500)
    print("IB selos:",await pg.eval_on_selector_all(".nvx","e=>e.map(x=>x.textContent)"),"|",(await pg.inner_text(".treegrid aside .list")).replace("\n"," | "))
    print("IB fontes:",await pg.evaluate("rankBonus(endSel(B()).p).map(x=>x.n+' '+JSON.stringify(x.alvo)+' '+x.src)"))
    print("errors",err);await b.close()
asyncio.run(main())
