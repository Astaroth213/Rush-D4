# Build da temporada 16 (Ball Lightning Sorc, 4v2jkg03): pontos da árvore e Paragon
import asyncio,http.server,threading,functools,json
from playwright.async_api import async_playwright
def serve():
  class Q(http.server.SimpleHTTPRequestHandler):
    def log_message(self,*a):pass
  s=http.server.ThreadingHTTPServer(('127.0.0.1',8786),functools.partial(Q,directory='/home/claude/rush-d4'));threading.Thread(target=s.serve_forever,daemon=True).start()
async def main():
  serve()
  async with async_playwright() as p:
    b=await p.chromium.launch(executable_path="/usr/bin/google-chrome",args=["--no-sandbox"])
    pg=await (await b.new_context(viewport={"width":1440,"height":950})).new_page();err=[];pg.on("pageerror",lambda e:err.append(str(e)));pg.on("console",lambda m:m.type=="error" and err.append(m.text))
    raw=open('/home/claude/rush-d4/testes/fixture_s16_sorc.json').read()
    await pg.route("**/mx",lambda r:r.fulfill(body=raw,content_type="application/json"))
    await pg.goto("http://127.0.0.1:8786/index.html");await pg.wait_for_timeout(600)
    await pg.evaluate("""async()=>{const raw=await (await fetch('/mx')).json();const b=normaliseMaxroll(raw,'https://maxroll.gg/d4/planner/4v2jkg03#1');S.builds=[b];S.active=b.id;save()}""")
    print(await pg.evaluate("B().profiles.map(p=>p.name+': arvore '+Object.values(treePts(p)).reduce((a,b)=>a+b,0)+' pts, paragon '+p.paragon.steps.map(s=>s.boards.map(x=>x.id+'('+x.ns.length+')').join(' ')).join('|'))"))
    await pg.evaluate("render()")
    for i in range(4):
      await pg.select_option("#followSel",str(i));await pg.click("nav [data-v=hab]");await pg.wait_for_timeout(400)
      print(i,"HAB:",(await pg.inner_text(".tbar")).replace("\n"," "),"| aviso:",(await pg.inner_text(".treecard")).split("\n")[1][:120] if await pg.query_selector(".treecard .msg") else "", "| nós acesos:",await pg.eval_on_selector_all("circle.n.on","e=>e.length"))
      await pg.click("nav [data-v=par]");await pg.wait_for_timeout(300)
      print(i,"PAR:",(await pg.inner_text(".pglist")).replace("\n"," ")[:200],"| pegas:",await pg.eval_on_selector_all(".pgn.on","e=>e.length"),"|",(await pg.inner_text("main")).count("importada antes"))
    await pg.screenshot(path="/tmp/sorc_par.png")
    await pg.click("nav [data-v=hab]");await pg.wait_for_timeout(300);await pg.screenshot(path="/tmp/sorc_hab.png")
    print("errors",err);await b.close()
asyncio.run(main())
