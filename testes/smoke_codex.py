# Itens e drops: masmorra do Codex de cada aspecto (data/<idioma>.json "cx")
import asyncio,json,http.server,threading,functools,os
from playwright.async_api import async_playwright
R=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FIX=open(os.path.join(R,'testes','fixture_warlock.json')).read()
h=functools.partial(http.server.SimpleHTTPRequestHandler,directory=R)
s=http.server.ThreadingHTTPServer(('127.0.0.1',8769),h); threading.Thread(target=s.serve_forever,daemon=True).start()
async def main():
  async with async_playwright() as p:
    b=await p.chromium.launch(); c=await b.new_context(viewport={"width":1366,"height":1000})
    await c.add_init_script("window.d4App={get:async(u)=>%s};"%json.dumps(FIX))
    pg=await c.new_page();err=[];pg.on("pageerror",lambda e:err.append(str(e)))
    await pg.goto("http://127.0.0.1:8769/index.html");await pg.wait_for_timeout(600)
    await pg.fill("#impUrl","https://maxroll.gg/d4/planner/teste01#1");await pg.click("#impGo");await pg.wait_for_timeout(900)
    await pg.click("nav [data-v=itens]");await pg.wait_for_timeout(400)
    t=await pg.inner_text("main")
    print("masmorra:", "Oldstones (Scosglen)" in t, "· mundo:", "não sai de masmorra" in t)
    print("errors",err)
asyncio.run(main())
