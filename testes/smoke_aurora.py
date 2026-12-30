# Comandos da Aurora Voz (simula o d4App.onAurora)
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
    ctx=await b.new_context(viewport={"width":1366,"height":900});pg=await ctx.new_page();err=[];pg.on("pageerror",lambda e:err.append(str(e)))
    await pg.add_init_script("window.d4App={onAurora:cb=>{window.__aur=cb}}")
    await pg.goto("http://127.0.0.1:8798/index.html");await pg.wait_for_timeout(600)
    print("sem build:",await pg.evaluate("window.__aur('proximo')"))
    raw=open('/home/claude/rush-d4/testes/fixture_s16_sorc.json').read()
    await pg.route("**/mx",lambda r:r.fulfill(body=raw,content_type="application/json"))
    await pg.evaluate("""async()=>{const raw=await (await fetch('/mx')).json();const b=normaliseMaxroll(raw,'https://maxroll.gg/d4/planner/4v2jkg03#1');S.builds=[b];S.active=b.id;S.view='agora';save();await render()}""")
    print("proximo:",await pg.evaluate("window.__aur('proximo')"))
    print("farmagora:",await pg.evaluate("window.__aur('farmagora')"))
    for v in ["craft","farm","itens","meu"]:
      await pg.evaluate(f"window.__aur('{v}')");await pg.wait_for_timeout(250);print(v,"->",await pg.evaluate("S.view"))
    print("erros:",err)
asyncio.run(main())
