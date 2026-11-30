# Itens lendários sem aspecto, aspecto em outro formato, build antiga reimportada e botão "Salvar dados"
import asyncio,json,http.server,threading,functools
from playwright.async_api import async_playwright
raw=json.load(open('/home/claude/rush-d4/testes/fixture_maxroll.json'))
d=json.loads(raw['data']) if isinstance(raw['data'],str) else raw['data']
d['items']['901']={"id":"Helm_Legendary_Generic_053"}
d['items']['902']={"id":"2HSword_Legendary_Generic_001","aspects":[{"id":578914}]}
d['items']['903']={"id":"Chest_Legendary_Generic_053","aspects":[{"nid":99999999}]}
lev=[p for p in d['profiles'] if p]
[q["items"].update({"4":901,"7":902,"5":903}) for q in lev]
raw['data']=json.dumps(d);FIX=json.dumps(raw)
def serve():
  h=functools.partial(http.server.SimpleHTTPRequestHandler,directory='/home/claude/rush-d4')
  class Q(h.func):
    def log_message(self,*a):pass
  s=http.server.ThreadingHTTPServer(('127.0.0.1',8767),functools.partial(Q,directory='/home/claude/rush-d4'));threading.Thread(target=s.serve_forever,daemon=True).start();return s
async def main():
  srv=serve()
  async with async_playwright() as p:
    b=await p.chromium.launch(executable_path="/usr/bin/google-chrome",args=["--no-sandbox"])
    c=await b.new_context(viewport={"width":1366,"height":900},accept_downloads=True)
    old={"id":"teste01","src":"maxroll","url":"https://maxroll.gg/d4/planner/teste01","name":"Velha","cls":"Sorcerer","profiles":[],"imported":"2026-11-30T00:00:00Z"}
    await c.add_init_script("window.d4App={get:async(u)=>%s};localStorage.setItem('rd4Builds',JSON.stringify([%s]));localStorage.setItem('rd4Active',JSON.stringify('teste01'))"%(json.dumps(FIX),json.dumps(old)))
    pg=await c.new_page();err=[];pg.on("pageerror",lambda e:err.append(str(e)))
    await pg.goto("http://127.0.0.1:8767/index.html");await pg.wait_for_timeout(800)
    bs=await pg.evaluate("JSON.parse(localStorage.getItem('rd4Builds'))")
    print("reimportada:",bs[0]['name'],"pv",bs[0].get('pv'),"versões",len(bs[0]['profiles']))
    its={i['slot']:(i['id'],i['aspects']) for i in bs[0]['profiles'][0]['items']}
    print("aspectos:",its.get('4'),its.get('7'),its.get('5'))
    await pg.click("nav [data-v=lev]");await pg.wait_for_timeout(300)
    txt=await pg.inner_text("#main")
    for k in ["Elmo lendário, qualquer aspecto","com aspecto novo","Legendary Generic","não marcou um aspecto"]:print(repr(k),k in txt)
    await pg.screenshot(path="/tmp/d4_itens.png",full_page=True)
    await pg.click("nav [data-v=builds]");await pg.wait_for_timeout(200)
    async with pg.expect_download() as dl: await pg.click("[data-raw=teste01]")
    f=await (await dl.value).path();print("arquivo salvo:",(await dl.value).suggested_filename,len(open(f).read())>1000)
    print("errors",err);await b.close()
  srv.shutdown()
asyncio.run(main())
