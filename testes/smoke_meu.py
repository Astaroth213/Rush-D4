# Meu personagem: print falso da dica de um item -> leitor de texto (Tesseract local) -> conferência -> comparação
import asyncio,http.server,threading,functools,sys
from playwright.async_api import async_playwright
def serve():
  class Q(http.server.SimpleHTTPRequestHandler):
    def log_message(self,*a):pass
  s=http.server.ThreadingHTTPServer(('127.0.0.1',8801),functools.partial(Q,directory='/tmp/srv'));threading.Thread(target=s.serve_forever,daemon=True).start()
TIP="""(it)=>{const al=pmAlvo(it);const ex=al.ex.slice(0,-1);const extra='+1.450 de vida máxima';
 const d=document.createElement('div');d.id='tipfake';d.style.cssText='position:fixed;left:0;top:0;width:380px;padding:18px;background:#0d0a09;border:1px solid #6b4a2a;font-family:Georgia,serif;color:#c9c0b4;font-size:15px;line-height:1.5;z-index:99999';
 d.innerHTML=`<div style="color:#d9883a;font-size:20px;text-transform:uppercase">${itemName(it)}</div><div style="color:#d9883a">${(SLOTS[it.slot]||"").replace(/ \\d/,"")} Lendário Ancestral</div><div>800 de Poder do Item</div><hr style="border-color:#443"><div>+1.650 de Armadura</div><hr style="border-color:#443">`+ex.map(a=>`<div>◆ ${a.t}</div>`).join('')+`<div>◆ ${extra}</div>`+al.tp.map(a=>`<div style="color:#9ac">⚒ ${a.t}</div>`).join('')+`<div style="margin-top:10px;font-style:italic;color:#8a7f72">Requer nível 60</div>`;
 document.body.appendChild(d);return {faltou:al.ex.slice(-1).map(a=>a.t),ex:ex.map(a=>a.t),tp:al.tp.map(a=>a.t)}}"""
async def main():
  serve()
  async with async_playwright() as p:
    b=await p.chromium.launch(executable_path="/usr/bin/google-chrome",args=["--no-sandbox"])
    ctx=await b.new_context(viewport={"width":1366,"height":900})
    await ctx.add_init_script("window.RD4_OCR_BASE='http://127.0.0.1:8801/cdn/npm/'")
    pg=await ctx.new_page();pg.on("response",lambda r:r.status>=400 and print("HTTP",r.status,r.url));err=[];pg.on("pageerror",lambda e:err.append(str(e)));pg.on("console",lambda m:m.type=="error" and err.append(m.text))
    await pg.goto("http://127.0.0.1:8801/app/index.html");await pg.wait_for_timeout(600)
    raw=open('/home/claude/rush-d4/testes/fixture_s16_sorc.json').read()
    await pg.route("**/mx",lambda r:r.fulfill(body=raw,content_type="application/json"))
    await pg.evaluate("""async()=>{const raw=await (await fetch('/mx')).json();const b=normaliseMaxroll(raw,'https://maxroll.gg/d4/planner/4v2jkg03#1');S.builds=[b];S.active=b.id;save();await render()}""")
    await pg.click("nav [data-v=meu]");await pg.wait_for_timeout(300)
    await pg.screenshot(path="/tmp/meu0.png",full_page=True)
    slot=sys.argv[1] if len(sys.argv)>1 else "4"
    info=await pg.evaluate("(sl)=>{const e=endSel(B());const it=e.p.items.find(x=>String(x.slot)===sl);return ("+TIP+")(it)}",slot)
    print("GUIA ex:",info["ex"],"| tp:",info["tp"],"| deixei de fora:",info["faltou"])
    el=await pg.query_selector("#tipfake");await el.screenshot(path="/tmp/tip.png");await pg.evaluate("document.getElementById('tipfake').remove()")
    await pg.set_input_files("#pmFile","/tmp/tip.png")
    for i in range(120):
      await pg.wait_for_timeout(1000)
      if await pg.query_selector(".pmconf") or "Não consegui" in (await pg.inner_text("#pmMsg")): break
    print("MSG:",await pg.inner_text("#pmMsg"))
    if await pg.query_selector(".pmconf"):
      print("CONF:",(await pg.inner_text(".pmconf")).replace("\n"," | ")[:900])
      print("LINHAS OCR:",await pg.evaluate("PM_PEND[0].linhas"))
      await pg.screenshot(path="/tmp/meu1.png",full_page=True)
      await pg.click("[data-pmok]");await pg.wait_for_timeout(300)
      print("RESUMO:",(await pg.inner_text(".pmacoes")).replace("\n"," | ")[:600])
      await pg.screenshot(path="/tmp/meu2.png",full_page=True)
    print("errors",err);await b.close()
asyncio.run(main())
