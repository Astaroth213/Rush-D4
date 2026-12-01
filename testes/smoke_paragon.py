# Desenho do Paragon (opção A): Maxroll (fixture Warlock) e Infinity Builds (códigos reais)
import asyncio,http.server,threading,functools,json
from playwright.async_api import async_playwright
R=json.load(open('/home/claude/rush-d4/testes/fixture_ib_codes.json'))
def serve():
  class Q(http.server.SimpleHTTPRequestHandler):
    def log_message(self,*a):pass
  s=http.server.ThreadingHTTPServer(('127.0.0.1',8784),functools.partial(Q,directory='/home/claude/rush-d4'));threading.Thread(target=s.serve_forever,daemon=True).start()
async def main():
  serve()
  async with async_playwright() as p:
    b=await p.chromium.launch(executable_path="/usr/bin/google-chrome",args=["--no-sandbox"])
    pg=await (await b.new_context(viewport={"width":1440,"height":1000})).new_page();err=[];pg.on("pageerror",lambda e:err.append(str(e)))
    raw=open('/home/claude/rush-d4/testes/fixture_warlock.json').read()
    await pg.route("**/maxroll-fixture",lambda r:r.fulfill(body=raw,content_type="application/json"))
    await pg.goto("http://127.0.0.1:8784/index.html");await pg.wait_for_timeout(500)
    b1=await pg.evaluate("""async()=>{const raw=await (await fetch('/maxroll-fixture')).json();const b=normaliseMaxroll(raw,'https://maxroll.gg/d4/planner/test#1');S.builds=[b];S.active=b.id;save();return b.profiles.length}""")
    await pg.evaluate("render()");await pg.click("nav [data-v=par]");await pg.wait_for_timeout(400)
    print("MAXROLL:",(await pg.inner_text("main")).replace("\n"," | ")[:500])
    print("casas desenhadas:",await pg.eval_on_selector_all(".pgn","e=>e.length"),"pegas:",await pg.eval_on_selector_all(".pgn.on","e=>e.length"))
    await pg.click('[data-pboard="1"]');await pg.wait_for_timeout(300)
    print("tab 2 pegas:",await pg.eval_on_selector_all(".pgn.on","e=>e.length"))
    for sel in ['.pgn.on[fill="#e3b341"]','.pgn[fill="#ff7a2f"],.pgn.on[fill="#ff7a2f"]','.pgn.on[fill="#4f8cff"]','.pgn[stroke="#e06c75"]']:
      el=await pg.query_selector(sel)
      if el:
        await el.hover();await pg.wait_for_timeout(150);print("TIP:",(await pg.inner_text(".pgwrap .tip")).replace("\n"," | "))
    await pg.screenshot(path="/tmp/par_mx.png")
    # Infinity Builds
    await pg.click("nav [data-v=builds]");await pg.click("[data-imptab=ib]");await pg.fill("#ibPa",R["P"]);await pg.fill("#ibGe",R["G"]);await pg.click("#ibGo");await pg.wait_for_timeout(900)
    await pg.click("nav [data-v=par]");await pg.wait_for_timeout(400)
    print("IB:",(await pg.inner_text(".pglist")).replace("\n"," | "));print("pegas:",await pg.eval_on_selector_all(".pgn.on","e=>e.length"))
    await pg.click('[data-pboard="2"]');await pg.wait_for_timeout(300);print("tab3 pegas:",await pg.eval_on_selector_all(".pgn.on","e=>e.length"), (await pg.inner_text("main")).count("girado"))
    await pg.screenshot(path="/tmp/par_ib.png")
    print("errors",err);await b.close()
asyncio.run(main())
