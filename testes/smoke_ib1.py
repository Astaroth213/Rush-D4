# Código "IB1.skills." (botão Copiar código) em versão 1, inclusive com dados aninhados
import asyncio,http.server,threading,functools,json
from playwright.async_api import async_playwright
C=json.load(open('/home/claude/rush-d4/testes/fixture_ib_sinteticos.json'))
def serve():
  class Q(http.server.SimpleHTTPRequestHandler):
    def log_message(self,*a):pass
  s=http.server.ThreadingHTTPServer(('127.0.0.1',8782),functools.partial(Q,directory='/home/claude/rush-d4'));threading.Thread(target=s.serve_forever,daemon=True).start()
async def main():
  serve()
  async with async_playwright() as p:
    b=await p.chromium.launch(executable_path="/usr/bin/google-chrome",args=["--no-sandbox"])
    pg=await (await b.new_context(viewport={"width":1440,"height":900})).new_page();err=[];pg.on("pageerror",lambda e:err.append(str(e)))
    await pg.goto("http://127.0.0.1:8782/index.html");await pg.wait_for_timeout(400)
    for k in ["gear","v1","v1n","pStr","pObj","pCode","pNum","pArr","pB64"]:
      await pg.click("nav [data-v=builds]");await pg.click("[data-imptab=ib]");await pg.fill("#ibSk",C[k]);await pg.click("#ibGo");await pg.wait_for_timeout(800)
      if k=="gear":print(k,"->",await pg.inner_text("#impMsg"));continue
      print(k,"-> tela",await pg.evaluate("S.view"),"| classe",await pg.evaluate("B().cls"),"| etapas",await pg.eval_on_selector_all("button.lvb","e=>e.length"),"| pontos finais",await pg.evaluate("Object.values(B().profiles.at(-1).trees[0].d).reduce((a,b)=>a+b,0)"))
    print("errors",err);await b.close()
asyncio.run(main())
