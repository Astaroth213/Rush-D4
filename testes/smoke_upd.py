import asyncio,json,http.server,threading,functools
from playwright.async_api import async_playwright
def serve():
  h=functools.partial(http.server.SimpleHTTPRequestHandler,directory='/home/claude/rush-d4')
  class Q(h.func):
    def log_message(self,*a):pass
  s=http.server.ThreadingHTTPServer(('127.0.0.1',8766),functools.partial(Q,directory='/home/claude/rush-d4')); threading.Thread(target=s.serve_forever,daemon=True).start(); return s
async def main():
  srv=serve()
  async with async_playwright() as p:
    b=await p.chromium.launch(executable_path="/usr/bin/google-chrome",args=["--no-sandbox"])
    c=await b.new_context(viewport={"width":1366,"height":900})
    await c.add_init_script("""window.__n=0;window.d4App={appVersion:()=>'0.1.0',onUpdated:(cb)=>{window.__cb=cb},checkUpdate:async()=>{window.__n++;return window.__n==1?{ok:true,nova:false,atual:'0.1.0'}:{ok:true,nova:true,pagina:true,version:'0.1.1',notas:['Teste A','Teste B']}},reload:async()=>{window.__rl=1},openReleases:async()=>{window.__rel=(window.__rel||0)+1},installUpdate:async()=>{window.__ins=(window.__ins||0)+1;if(window.__pc)window.__pc({got:5242880,total:83886080});await new Promise(r=>setTimeout(r,150));return window.__ins==1?{ok:false,erro:'http 404'}:{ok:true}},onInstProg:(cb)=>{window.__pc=cb}};""")
    pg=await c.new_page();err=[];pg.on("pageerror",lambda e:err.append(str(e)))
    await pg.goto("http://127.0.0.1:8766/index.html");await pg.wait_for_timeout(500)
    print("ver:",await pg.inner_text("#ver"))
    await pg.click("#updBtn");await pg.wait_for_timeout(200);print("1:",await pg.inner_text("#banner"))
    await pg.click("#updBtn");await pg.wait_for_timeout(200);print("2:",await pg.inner_text("#banner"))
    await pg.click("#updReload");print("reload:",await pg.evaluate("window.__rl"))
    await pg.evaluate("window.__cb({ok:true,nova:false,precisaExe:true,version:'0.2.0'})");print("3:",await pg.inner_text("#banner"))
    await pg.click("nav [data-v=builds]");await pg.wait_for_timeout(200);print("banner kept:",bool(await pg.inner_text("#banner")))
    await pg.evaluate("window.__cb({ok:true,nova:false,precisaExe:true,version:'0.2.0'})")
    await pg.click("#updExe");await pg.wait_for_timeout(50);print("4 durante:",await pg.inner_text("#updExe"))
    await pg.wait_for_timeout(300);print("4 falha:",await pg.inner_text("#banner"))
    await pg.click("#updRel");print("abriu downloads:",await pg.evaluate("window.__rel"))
    await pg.evaluate("window.__cb({ok:true,nova:false,precisaExe:true,version:'0.2.0'})")
    await pg.click("#updExe");await pg.wait_for_timeout(400);print("5 ok:",await pg.inner_text("#banner"))
    await pg.screenshot(path="/tmp/d4_upd.png")
    print("errors",err);await b.close()
  srv.shutdown()
asyncio.run(main())
