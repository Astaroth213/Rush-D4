# Árvore de habilidades (opção A) e aba Chefes com a build Warlock real
import asyncio,json,http.server,threading,functools
from playwright.async_api import async_playwright
FIX=open('/home/claude/rush-d4/testes/fixture_warlock.json').read()
def serve():
  h=functools.partial(http.server.SimpleHTTPRequestHandler,directory='/home/claude/rush-d4')
  class Q(h.func):
    def log_message(self,*a):pass
  s=http.server.ThreadingHTTPServer(('127.0.0.1',8769),functools.partial(Q,directory='/home/claude/rush-d4'));threading.Thread(target=s.serve_forever,daemon=True).start();return s
async def main():
  srv=serve()
  async with async_playwright() as p:
    b=await p.chromium.launch(executable_path="/usr/bin/google-chrome",args=["--no-sandbox"])
    c=await b.new_context(viewport={"width":1440,"height":900})
    await c.add_init_script("window.d4App={get:async(u)=>%s}"%json.dumps(FIX))
    pg=await c.new_page();err=[];pg.on("pageerror",lambda e:err.append(str(e)));pg.on("console",lambda m:err.append(m.text) if m.type=="error" and "404" not in m.text else None)
    await pg.goto("http://127.0.0.1:8769/index.html");await pg.wait_for_timeout(500)
    await pg.click("nav [data-v=builds]");await pg.fill("#impUrl","https://maxroll.gg/d4/planner/6b83z10i#5");await pg.click("#impGo");await pg.wait_for_timeout(900)
    # barra no leveling com nomes certos
    t=await pg.inner_text("#main");print("barra:",[x for x in ["Comandar Decaídos","Sigilo de Evocações"] if x in t],[l for l in t.split("\n") if "Lunatic" in l][:3])
    await pg.click("nav [data-v=hab]");await pg.wait_for_timeout(500)
    print("versão:",await pg.eval_on_selector("#followSel","e=>e.options[e.selectedIndex].text"))
    print("nós:",await pg.eval_on_selector_all(".treewrap circle","e=>e.length"),"acesos:",await pg.eval_on_selector_all(".treewrap circle.on","e=>e.length"))
    print("lado:",(await pg.inner_text("aside.card"))[:400].replace("\n"," | "))
    await pg.screenshot(path="/tmp/t_arv1.png")
    # hover tooltip num modificador da build
    box=await pg.eval_on_selector('.treewrap circle[data-n="932"]',"e=>{const r=e.getBoundingClientRect();return [r.x+r.width/2,r.y+r.height/2]}")
    await pg.mouse.move(box[0],box[1]);await pg.wait_for_timeout(200)
    print("dica:",(await pg.inner_text(".tip")).replace("\n"," | "),await pg.eval_on_selector(".tip","e=>e.hidden"))
    await pg.screenshot(path="/tmp/t_arv2.png")
    # zoom e clique
    await pg.mouse.wheel(0,-300);await pg.wait_for_timeout(150)
    box=await pg.eval_on_selector('.treewrap circle[data-n="836"]',"e=>{const r=e.getBoundingClientRect();return [r.x+r.width/2,r.y+r.height/2]}")
    await pg.mouse.click(box[0],box[1]);await pg.wait_for_timeout(300)
    print("selecionado:",(await pg.inner_text("aside.card"))[:80].replace("\n"," | "))
    await pg.click("[data-tall]");await pg.wait_for_timeout(200);await pg.screenshot(path="/tmp/t_arv3.png")
    # chefes
    await pg.click("nav [data-v=chefes]");await pg.wait_for_timeout(400)
    await pg.select_option("#followSel",label="Midgame");await pg.wait_for_timeout(300)
    t=await pg.inner_text("#main");i=t.find("Qual farmar primeiro");print("rota:",t[i:i+700].replace("\n"," | "))
    await pg.screenshot(path="/tmp/t_chef.png",full_page=True)
    await pg.click("#chefTodas");await pg.wait_for_timeout(200)
    await pg.click("#chefOnly");await pg.wait_for_timeout(200);print("todos chefes:",await pg.eval_on_selector_all("li.boss","e=>e.length"))
    # itens
    await pg.click("nav [data-v=itens]");await pg.wait_for_timeout(300)
    t=await pg.inner_text("#main");print("itens:",[l for l in t.split("\n") if "Grigoire" in l or "Zir" in l or "lista geral" in l][:6])
    await pg.screenshot(path="/tmp/t_itens.png",full_page=True)
    print("errors",err);await b.close()
  srv.shutdown()
asyncio.run(main())
