import asyncio,json,http.server,threading,functools
from playwright.async_api import async_playwright
FIX=open('/home/claude/rush-d4/testes/fixture_paragon_obj.json').read()
def serve():
  h=functools.partial(http.server.SimpleHTTPRequestHandler,directory='/home/claude/rush-d4')
  class Q(h.func):
    def log_message(self,*a):pass
  s=http.server.ThreadingHTTPServer(('127.0.0.1',8779),functools.partial(Q,directory='/home/claude/rush-d4'));threading.Thread(target=s.serve_forever,daemon=True).start();return s
async def main():
  srv=serve()
  async with async_playwright() as p:
    b=await p.chromium.launch(executable_path="/usr/bin/google-chrome",args=["--no-sandbox"])
    c=await b.new_context(viewport={"width":1366,"height":900})
    await c.add_init_script("window.d4App={get:async(u)=>%s}"%json.dumps(FIX))
    pg=await c.new_page();err=[];pg.on("pageerror",lambda e:err.append(str(e)))
    await pg.goto("http://127.0.0.1:8779/index.html");await pg.wait_for_timeout(400)
    await pg.click("nav [data-v=builds]");await pg.fill("#impUrl","https://maxroll.gg/d4/planner/6b83z10i#2");await pg.click("#impGo");await pg.wait_for_timeout(800)
    await pg.click("nav [data-v=lev]");await pg.wait_for_timeout(300)
    await pg.screenshot(path="/tmp/real_lev1.png",full_page=True)
    print((await pg.inner_text("#main"))[:1800])
    stages=await pg.query_selector_all("[data-stage]")
    print("stages",len(stages))
    if len(stages)>2:
      await stages[2].click();await pg.wait_for_timeout(300);t=await pg.inner_text("#main");print("--- starter ---\n",t[t.find("ITENS"):][:900])
      await pg.screenshot(path="/tmp/real_lev3.png",full_page=True)
    await pg.click("nav [data-v=itens]");await pg.wait_for_timeout(300);t=await pg.inner_text("#main");print("--- itens ---\n",t[:1500])
    await pg.screenshot(path="/tmp/real_itens.png",full_page=True)
    print("errors",err);await b.close()
  srv.shutdown()
asyncio.run(main())
