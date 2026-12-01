# Leveling: árvore por nível (opção A) e seletor "Seguindo" (opção C) com a build Warlock real
import asyncio,json,http.server,threading,functools
from playwright.async_api import async_playwright
FIX=open('/home/claude/rush-d4/testes/fixture_warlock.json').read()
def serve():
  h=functools.partial(http.server.SimpleHTTPRequestHandler,directory='/home/claude/rush-d4')
  class Q(h.func):
    def log_message(self,*a):pass
  s=http.server.ThreadingHTTPServer(('127.0.0.1',8771),functools.partial(Q,directory='/home/claude/rush-d4'));threading.Thread(target=s.serve_forever,daemon=True).start();return s
async def main():
  srv=serve()
  async with async_playwright() as p:
    b=await p.chromium.launch(executable_path="/usr/bin/google-chrome",args=["--no-sandbox"])
    c=await b.new_context(viewport={"width":1440,"height":900})
    await c.add_init_script("window.d4App={get:async(u)=>%s}"%json.dumps(FIX))
    pg=await c.new_page();err=[];pg.on("pageerror",lambda e:err.append(str(e)))
    await pg.goto("http://127.0.0.1:8771/index.html");await pg.wait_for_timeout(400)
    # sem número no link: usa a versão marcada no Planner (Endgame)
    await pg.click("nav [data-v=builds]");await pg.fill("#impUrl","https://maxroll.gg/d4/planner/6b83z10i");await pg.click("#impGo");await pg.wait_for_timeout(900)
    sel=lambda: pg.eval_on_selector("#followSel","e=>e.options[e.selectedIndex].text")
    print("sem #:",await sel(),"| tela:",await pg.evaluate("S.view"))
    # com #2: segue a 2ª versão (1-70 Leveling)
    await pg.click("nav [data-v=builds]");await pg.fill("#impUrl","https://maxroll.gg/d4/planner/6b83z10i#2");await pg.click("#impGo");await pg.wait_for_timeout(900)
    print("com #2:",await sel(),"| tela:",await pg.evaluate("S.view"))
    t=await pg.inner_text("header.top");print("cabeçalho:",t.replace("\n"," | ")[:160])
    print("níveis:",[x.replace("\n"," ") for x in await pg.eval_on_selector_all("button.lvb","e=>e.map(x=>x.innerText)")])
    print("agora:",(await pg.inner_text(".levtree aside:last-child")).replace("\n"," | ")[:200])
    # vai para o nível 25 (respec)
    await pg.click('button.lvb[data-lstep="5"]');await pg.wait_for_timeout(400)
    print("nv25:",(await pg.inner_text(".levtree aside:last-child")).replace("\n"," | ")[:420])
    print("add:",await pg.eval_on_selector_all(".treewrap circle.add","e=>e.length"),"rem:",await pg.eval_on_selector_all(".treewrap circle.rem","e=>e.length"))
    await pg.screenshot(path="/tmp/t_lev25.png")
    # dica num ponto que sai (respec)
    rid=await pg.eval_on_selector(".treewrap circle.rem","e=>e.dataset.n")
    box=await pg.eval_on_selector(f'.treewrap circle[data-n="{rid}"]',"e=>{const r=e.getBoundingClientRect();return [r.x+r.width/2,r.y+r.height/2]}")
    await pg.mouse.move(box[0],box[1]);await pg.wait_for_timeout(200);print("dica rem:",(await pg.inner_text(".tip")).replace("\n"," | ")[:150])
    # marcar tudo e ver o ponto ficar feito
    while True:
      cbs=await pg.query_selector_all(".levtree aside:last-child input[type=checkbox]:not(:checked)")
      if not cbs: break
      await cbs[0].click();await pg.wait_for_timeout(80)
    await pg.wait_for_timeout(200);print("nv25 feito:",await pg.eval_on_selector('button.lvb[data-lstep="5"] .dot',"e=>e.className"))
    # botão próximo nível e fim do leveling
    await pg.click('button.lvb[data-lstep="8"]');await pg.wait_for_timeout(300)
    nxt=await pg.inner_text(".levtree aside:first-child .btn");print("último nível, botão:",nxt)
    await pg.click(".levtree aside:first-child .btn");await pg.wait_for_timeout(400);print("depois:",await sel(),"| tela:",await pg.evaluate("S.view"))
    # trocar no seletor para Midgame: vai para endgame
    await pg.select_option("#followSel",label="Midgame");await pg.wait_for_timeout(400);print("Midgame -> tela:",await pg.evaluate("S.view"),"| itens:",(await pg.evaluate("endSel(B()).p.name")))
    await pg.click("nav [data-v=chefes]");await pg.wait_for_timeout(300);t=await pg.inner_text("#main");print("chefes rota tem Fornalha:","Fornalha" in t)
    await pg.select_option("#followSel",index=1);await pg.wait_for_timeout(300);print("volta leveling -> tela:",await pg.evaluate("S.view"))
    await pg.screenshot(path="/tmp/t_lev1.png")
    print("errors",err);await b.close()
  srv.shutdown()
asyncio.run(main())
