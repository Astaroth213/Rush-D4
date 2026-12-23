# Aba Filtros: o código gerado tem o mesmo formato dos filtros da Maxroll e muda com as opções
import asyncio,http.server,threading,functools,base64,json
from playwright.async_api import async_playwright
def serve():
  class Q(http.server.SimpleHTTPRequestHandler):
    def log_message(self,*a):pass
  s=http.server.ThreadingHTTPServer(('127.0.0.1',8796),functools.partial(Q,directory='/home/claude/rush-d4'));threading.Thread(target=s.serve_forever,daemon=True).start()
async def main():
  serve()
  async with async_playwright() as p:
    b=await p.chromium.launch(executable_path="/usr/bin/google-chrome",args=["--no-sandbox"])
    ctx=await b.new_context(viewport={"width":1366,"height":900});pg=await ctx.new_page();err=[];pg.on("pageerror",lambda e:err.append(str(e)))
    await pg.goto("http://127.0.0.1:8796/index.html");await pg.wait_for_timeout(600)
    raw=open('/home/claude/rush-d4/testes/fixture_s16_sorc.json').read()
    await pg.route("**/mx",lambda r:r.fulfill(body=raw,content_type="application/json"))
    await pg.evaluate("""async()=>{const raw=await (await fetch('/mx')).json();const b=normaliseMaxroll(raw,'https://maxroll.gg/d4/planner/4v2jkg03#1');S.builds=[b];S.active=b.id;save();await render()}""")
    # mesmas regras da Maxroll, byte a byte
    print("REGRA IGUAL À MAXROLL:",await pg.evaluate("""()=>{const b=B();const mx=pbCampos(B64D(b.filtros[0].c)).filter(f=>f.fn===1).map(f=>B64E(Uint8Array.from(f.raw)));
      const a=B64E(Uint8Array.from(ftRegra("mythics",2,0xffd7a6f8,[ftCond(1,{v1:32})])));const c=B64E(Uint8Array.from(ftRegra("codex upgrade",2,0xffc6e98a,[ftCond(3,{v3:1})])));
      return [a===mx[0],c===mx[2]]}"""))
    await pg.click("nav [data-v=filtros]");await pg.wait_for_timeout(400)
    cod=await pg.input_value("#ftCod");print("CÓDIGO:",cod[:60],"…",len(cod))
    print("LIDO DE VOLTA:",await pg.evaluate("c=>JSON.stringify(filtroLer(c))",cod))
    await pg.screenshot(path="/tmp/ft1.png",full_page=True)
    await pg.click("[data-ftnivel=rigido]");await pg.wait_for_timeout(200)
    print("RÍGIDO:",await pg.evaluate("c=>filtroLer(c).regras.join(' | ')",await pg.input_value("#ftCod")))
    await pg.check("[data-ftesc='3']");await pg.wait_for_timeout(200)
    await pg.select_option("[data-ftga]","4");await pg.wait_for_timeout(200)
    await pg.fill("#ftNome","Meu filtro");await pg.press("#ftNome","Tab");await pg.wait_for_timeout(200)
    c2=await pg.input_value("#ftCod");print("NOME:",await pg.evaluate("c=>filtroLer(c).nome",c2),"| nível:",await pg.evaluate("ftS().nivel"))
    open('/tmp/ft_code.txt','w').write(c2)
    await pg.screenshot(path="/tmp/ft2.png",full_page=True)
    await pg.click("nav [data-v=itens]");await pg.wait_for_timeout(300)
    print("ITENS AINDA TEM FILTROS?",await pg.eval_on_selector_all("[data-filtro]","e=>e.length"))
    await pg.evaluate("S.builds=[];S.active=null;save();render()");await pg.click("nav [data-v=filtros]");await pg.wait_for_timeout(300)
    print("SEM BUILD:",(await pg.input_value("#ftCod"))[:30], await pg.evaluate("c=>filtroLer(c).regras.length",await pg.input_value("#ftCod")))
    print("errors",err);await b.close()
asyncio.run(main())
