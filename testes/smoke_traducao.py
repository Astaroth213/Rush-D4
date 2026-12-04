# Tradução das dicas (tradutor simulado, inclusive limite do dia) e filtros copiados em português
import asyncio,http.server,threading,functools,json,base64,urllib.parse
from playwright.async_api import async_playwright
def serve():
  class Q(http.server.SimpleHTTPRequestHandler):
    def log_message(self,*a):pass
  s=http.server.ThreadingHTTPServer(('127.0.0.1',8792),functools.partial(Q,directory='/home/claude/rush-d4'));threading.Thread(target=s.serve_forever,daemon=True).start()
CHAMADAS=[0];LIMITE=[10**9]
async def tradutor(route):
  q=urllib.parse.parse_qs(urllib.parse.urlparse(route.request.url).query)['q'][0]
  CHAMADAS[0]+=1
  if CHAMADAS[0]>LIMITE[0]:
    await route.fulfill(json={"responseData":{"translatedText":"MYMEMORY WARNING: YOU USED ALL AVAILABLE FREE TRANSLATIONS FOR TODAY"},"quotaFinished":True,"responseStatus":429},headers={"Access-Control-Allow-Origin":"*"});return
  await route.fulfill(json={"responseData":{"translatedText":"PT: "+q.replace("'","&#39;")},"responseStatus":200,"quotaFinished":False},headers={"Access-Control-Allow-Origin":"*"})
async def main():
  serve()
  async with async_playwright() as p:
    b=await p.chromium.launch(executable_path="/usr/bin/google-chrome",args=["--no-sandbox"])
    ctx=await b.new_context(viewport={"width":1366,"height":900},permissions=["clipboard-read","clipboard-write"])
    pg=await ctx.new_page();err=[];pg.on("pageerror",lambda e:err.append(str(e)))
    raw=open('/home/claude/rush-d4/testes/fixture_s16_sorc.json').read();FIX=json.loads(raw)
    await pg.route("**/mx",lambda r:r.fulfill(body=raw,content_type="application/json"))
    await pg.route("https://api.mymemory.translated.net/**",tradutor)
    await pg.goto("http://127.0.0.1:8792/index.html");await pg.wait_for_timeout(600)
    await pg.evaluate("""async()=>{const raw=await (await fetch('/mx')).json();const b=normaliseMaxroll(raw,'x');S.builds=[b];S.active=b.id;S.lang='ptBR';save()}""")
    await pg.evaluate("render()");await pg.select_option("#followSel","0")
    await pg.click("nav [data-v=itens]");await pg.wait_for_timeout(2500)
    t=await pg.inner_text("details.nota");print("DICAS:",t.replace("\n"," | ")[:420]);print("chamadas:",CHAMADAS[0])
    await pg.screenshot(path="/tmp/tr.png")
    await pg.click("[data-trmodo='1']");await pg.wait_for_timeout(200);print("ORIGINAL:",(await pg.inner_text("details.nota")).replace("\n"," | ")[60:200])
    await pg.click("[data-trmodo='0']");await pg.wait_for_timeout(200)
    # cache: recarrega e não chama de novo
    n0=CHAMADAS[0];await pg.reload();await pg.wait_for_timeout(800);await pg.click("nav [data-v=itens]");await pg.wait_for_timeout(800);print("chamadas depois de recarregar:",CHAMADAS[0]-n0)
    # limite do dia em outra tela
    LIMITE[0]=CHAMADAS[0]+2;await pg.click("nav [data-v=hab]");await pg.wait_for_timeout(2500)
    print("LIMITE:",[x for x in (await pg.inner_text("main")).split("\n") if "limite" in x][:1])
    # filtros
    await pg.click("nav [data-v=itens]");await pg.wait_for_timeout(300)
    await pg.click("details:has-text('regras do filtro') summary");print("REGRAS:",(await pg.inner_text("details:has-text('regras do filtro')")).replace("\n"," ")[:400])
    await pg.click("[data-filtro='0']");await pg.wait_for_timeout(200);cod=await pg.evaluate("navigator.clipboard.readText()")
    ident=await pg.evaluate("c=>filtroTraduzir(c,x=>x)",FIX['data']['lootFilters'][0]['code'])
    print("ida e volta igual ao original:",ident==FIX['data']['lootFilters'][0]['code'])
    print("código PT lido de novo:",await pg.evaluate("c=>filtroLer(c)",cod))
    print("errors",err);await b.close()
    open('/tmp/filtro_pt.txt','w').write(cod)
asyncio.run(main())
