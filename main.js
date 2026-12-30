const { app, BrowserWindow, Menu, shell, ipcMain, net } = require('electron');
const path = require('path');
const fs = require('fs');

let janela = null;
const enviar = (canal, dado) => { if (janela && !janela.isDestroyed()) janela.webContents.send(canal, dado); };

/* ---------- Internet: só os dados do Planner da Maxroll (ao importar) e o tradutor das dicas (MyMemory) ---------- */
const PERMITIDOS = ['planners.maxroll.gg', 'api.mymemory.translated.net'];
ipcMain.handle('net-get', async (_e, url) => {
  const u = new URL(url);
  if (u.protocol !== 'https:' || !PERMITIDOS.includes(u.hostname)) throw new Error('link não permitido');
  const r = await net.fetch(u.toString(), { headers: { Accept: 'application/json', 'User-Agent': 'RushD4/' + app.getVersion() + ' (+https://github.com/Astaroth213/Rush-D4)' } });
  if (!r.ok) throw new Error('http ' + r.status);
  return await r.text();
});

/* ---------- Dados do jogo (nomes oficiais em inglês, português e chinês) ---------- */
const LANGS = ['enUS','ptBR','zhCN'];
const EXTRAS = ['arvores', 'chefes'];
const DADOS_USER = () => path.join(app.getPath('userData'), 'data');
ipcMain.handle('data-get', async (_e, lang) => {
  if (!LANGS.includes(lang) && !EXTRAS.includes(lang)) throw new Error('idioma');
  const baixado = path.join(DADOS_USER(), lang + '.json');
  if (fs.existsSync(baixado)) return fs.readFileSync(baixado, 'utf8');
  return fs.readFileSync(path.join(__dirname, 'data', lang + '.json'), 'utf8');
});

/* ---------- Página: a do programa ou a atualizada pelo GitHub ---------- */
const BUNDLED = () => path.join(__dirname, 'index.html');
const PAGE_FILE = () => path.join(app.getPath('userData'), 'pagina.html');
const VER_FILE = () => path.join(app.getPath('userData'), 'versao-local.json');
const verOf = (txt) => { const m = String(txt).match(/name="rush-d4-version" content="([\d.]+)"/); return m ? m[1].split('.').map(Number) : [0]; };
const cmpVer = (a, b) => { for (let i = 0; i < Math.max(a.length, b.length); i++) { const d = (a[i] || 0) - (b[i] || 0); if (d) return d; } return 0; };
function paginaAtual() {
  try {
    if (fs.existsSync(PAGE_FILE()) && cmpVer(verOf(fs.readFileSync(PAGE_FILE(), 'utf8')), verOf(fs.readFileSync(BUNDLED(), 'utf8'))) >= 0) return PAGE_FILE();
  } catch {}
  return BUNDLED();
}
const lerLocal = () => { try { return JSON.parse(fs.readFileSync(VER_FILE(), 'utf8')); } catch { return {}; } };

/* ---------- Atualização automática pelo GitHub (Astaroth213/Rush-D4) ---------- */
const REPO_RAW = 'https://raw.githubusercontent.com/Astaroth213/Rush-D4/main/';
const baixar = async (u) => { const r = await net.fetch(u + (u.includes('?') ? '&' : '?') + 't=' + Date.now(), { cache: 'no-store' }); if (!r.ok) throw new Error('http ' + r.status); return r; };
let verificando = null;
async function procurarAtualizacao(manual) {
  if (verificando) return verificando;
  verificando = (async () => {
    try {
      const info = await (await baixar(REPO_RAW + 'versao.json')).json();
      const remota = String(info.version || '').split('.').map(Number);
      const atual = verOf(fs.readFileSync(paginaAtual(), 'utf8'));
      const local = lerLocal();
      let paginaNova = false, dadosNovos = false;
      if (cmpVer(remota, atual) > 0) {
        const txt = await (await baixar(REPO_RAW + 'index.html')).text();
        if (txt.length > 15 * 1024 * 1024 || !/<title>Rush D4<\/title>/.test(txt) || cmpVer(verOf(txt), remota) !== 0) throw new Error('arquivo da página inválido');
        fs.writeFileSync(PAGE_FILE(), txt);
        paginaNova = true;
      }
      if (info.dados && info.dados !== local.dados) {
        fs.mkdirSync(DADOS_USER(), { recursive: true });
        for (const l of LANGS) {
          const t = await (await baixar(REPO_RAW + 'data/' + l + '.json')).text();
          const d = JSON.parse(t);
          if (!d.u || !d.a || Object.keys(d.u).length < 100) throw new Error('dados incompletos (' + l + ')');
          fs.writeFileSync(path.join(DADOS_USER(), l + '.json'), t);
        }
        for (const x of EXTRAS) {
          const t = await (await baixar(REPO_RAW + 'data/' + x + '.json')).text();
          const d = JSON.parse(t);
          if (x === 'arvores' && (!d.classes || Object.keys(d.classes).length < 5)) throw new Error('dados incompletos (' + x + ')');
          if (x === 'chefes' && (!Array.isArray(d.chefes) || d.chefes.length < 5)) throw new Error('dados incompletos (' + x + ')');
          fs.writeFileSync(path.join(DADOS_USER(), x + '.json'), t);
        }
        local.dados = info.dados; fs.writeFileSync(VER_FILE(), JSON.stringify(local));
        dadosNovos = true;
      }
      const precisaExe = !!(info.exe_minimo && cmpVer(String(info.exe_minimo).split('.').map(Number), app.getVersion().split('.').map(Number)) > 0);
      const res = { ok: true, nova: paginaNova || dadosNovos, pagina: paginaNova, dados: dadosNovos, version: info.version, atual: atual.join('.'), notas: Array.isArray(info.notas) ? info.notas.slice(0, 12) : [], precisaExe };
      if (res.nova || precisaExe) enviar('atualizado', res);
      return res;
    } catch (e) {
      return manual ? { ok: false, erro: String(e.message || e) } : null;
    } finally { setTimeout(() => { verificando = null; }, 0); }
  })();
  return verificando;
}
ipcMain.handle('check-update', () => procurarAtualizacao(true));
ipcMain.on('app-version', (e) => { e.returnValue = app.getVersion(); });
ipcMain.handle('open-releases', () => shell.openExternal('https://github.com/Astaroth213/Rush-D4/releases/latest'));

/* ---------- Instalar a versão nova do programa (baixa o instalador da página de downloads e abre) ---------- */
const INST_URL = 'https://github.com/Astaroth213/Rush-D4/releases/latest/download/Rush-D4-Instalador.exe';
ipcMain.handle('install-update', async (e) => {
  try {
    const os = require('os');
    const r = await net.fetch(INST_URL, { cache: 'no-store', headers: { 'User-Agent': 'RushD4/' + app.getVersion() + ' (+https://github.com/Astaroth213/Rush-D4)' } });
    if (!r.ok) throw new Error('http ' + r.status);
    const total = +r.headers.get('content-length') || 0;
    const destino = path.join(os.tmpdir(), 'Rush-D4-Instalador.exe');
    const out = fs.createWriteStream(destino);
    const leitor = r.body.getReader();
    let got = 0, ultimo = 0;
    for (;;) {
      const { done, value } = await leitor.read();
      if (done) break;
      got += value.length;
      if (!out.write(Buffer.from(value))) await new Promise((ok) => out.once('drain', ok));
      if (got - ultimo > 512 * 1024) { ultimo = got; e.sender.send('inst-prog', { got, total }); }
    }
    await new Promise((ok, falha) => out.end((err) => (err ? falha(err) : ok())));
    if (got < 10 * 1024 * 1024 || (total && got !== total)) throw new Error('download incompleto');
    const { spawn } = require('child_process');
    spawn(destino, [], { detached: true, stdio: 'ignore' }).unref();
    setTimeout(() => app.quit(), 800);
    return { ok: true };
  } catch (err) {
    return { ok: false, erro: String(err.message || err) };
  }
});

/* ===== Ligação com a Aurora Voz (só neste PC) =====
   A Aurora manda pedidos para http://127.0.0.1:47614/aurora?acao=... e o app troca de aba ou responde o próximo passo.
   Só aceita conexões do próprio computador e só uma lista fixa de ações. Não mexe no jogo. */
const AURORA_ACOES = ['proximo', 'mostrar', 'agora', 'builds', 'lev', 'hab', 'par', 'itens', 'filtros', 'craft', 'meu', 'chefes', 'farm', 'farmagora', 'cfg'];
let auroraN = 0;
const auroraEspera = new Map();
ipcMain.on('aurora-resp', (_e, d) => { const f = auroraEspera.get(d && d.id); if (f) { auroraEspera.delete(d.id); f(String(d.texto || '')); } });
function iniciarAurora() {
  const http = require('http');
  const srv = http.createServer((req, res) => {
    const fim = (cod, obj) => { res.writeHead(cod, { 'Content-Type': 'application/json; charset=utf-8' }); res.end(JSON.stringify(obj)); };
    const ip = req.socket.remoteAddress || '';
    if (!['127.0.0.1', '::1', '::ffff:127.0.0.1'].includes(ip) || req.headers.origin) return fim(403, { erro: 'só deste PC' });
    const u = new URL(req.url, 'http://127.0.0.1');
    if (u.pathname !== '/aurora') return fim(404, { erro: 'não existe' });
    const acao = u.searchParams.get('acao') || '';
    if (!AURORA_ACOES.includes(acao)) return fim(400, { erro: 'ação desconhecida' });
    if (!janela || janela.isDestroyed()) return fim(503, { erro: 'sem janela' });
    if (acao === 'mostrar' || (acao !== 'proximo' && acao !== 'farmagora')) { if (janela.isMinimized()) janela.restore(); janela.show(); janela.focus(); }
    const id = ++auroraN;
    const t = setTimeout(() => { auroraEspera.delete(id); fim(200, { texto: '' }); }, 3000);
    auroraEspera.set(id, (texto) => { clearTimeout(t); fim(200, { texto }); });
    janela.webContents.send('aurora', { id, acao });
  });
  srv.on('error', () => {});
  srv.listen(47614, '127.0.0.1');
}

function criarJanela() {
  janela = new BrowserWindow({
    width: 1360, height: 860, minWidth: 900, minHeight: 600, backgroundColor: '#110d0d',
    title: 'Rush D4', icon: path.join(__dirname, 'icon.ico'),
    webPreferences: { preload: path.join(__dirname, 'preload.js'), contextIsolation: true, nodeIntegration: false, sandbox: true }
  });
  Menu.setApplicationMenu(null);
  janela.webContents.setWindowOpenHandler(({ url }) => { if (/^https:\/\//.test(url)) shell.openExternal(url); return { action: 'deny' }; });
  janela.webContents.on('will-navigate', (e, url) => { if (!url.startsWith('file:')) { e.preventDefault(); if (/^https:\/\//.test(url)) shell.openExternal(url); } });
  janela.loadFile(paginaAtual());
  janela.webContents.once('did-finish-load', () => setTimeout(() => procurarAtualizacao(false), 3000));
  setInterval(() => procurarAtualizacao(false), 6 * 60 * 60 * 1000);
}
ipcMain.handle('reload-page', () => { if (janela && !janela.isDestroyed()) janela.loadFile(paginaAtual()); return true; });

app.whenReady().then(() => { criarJanela(); iniciarAurora(); });
app.on('window-all-closed', () => app.quit());
