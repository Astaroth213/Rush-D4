"""Completa os nomes de itens únicos e talismãs e grava os conjuntos de talismãs, no idioma do jogo.

Grava em data/<idioma>.json:
  u  : acrescenta os únicos e talismãs que faltam (nome do jogo)
  ci : { "<id do talismã>": "<id do conjunto>" }
  cs : { "<id do conjunto>": [nome, [[peças, bônus], ...]] }

Entrada: a pasta json/ do parse.js (DiabloTools/d4data) com base/meta/Item, base/meta/SetItemBonus,
base/meta/Affix e <idioma>_Text/meta/StringList.

Uso: python3 tools/gerar_itens.py <pasta json>
"""
import json, os, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from d4texto import Ctx, limpar, idioma
J = sys.argv[1].rstrip('/') + '/'
REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
LANGS = ['enUS', 'ptBR', 'zhCN']  # inglês, português e chinês (os idiomas dos guias)
load = lambda f: json.load(open(f, encoding='utf-8'))
ITEM = J + 'base/meta/Item/'
QUER = re.compile(r'(_Unique_|^Talisman_Charm_|^Talisman_Seal_)')

itens = {}   # id -> set id (ou '')
for f in sorted(os.listdir(ITEM)):
    if not f.endswith('.itm.json'): continue
    iid = f[:-9]
    if not QUER.search(iid): continue
    try: d = load(ITEM + f)
    except Exception: continue
    s = (d.get('snoSetItemBonus') or {}).get('name') or ''
    itens[iid] = s
conjuntos = {}
for s in sorted({v for v in itens.values() if v}):
    f = J + f'base/meta/SetItemBonus/{s}.set.json'
    if not os.path.exists(f): continue
    tiers = []
    for t in load(f).get('ptTiers', []):
        a = (t.get('snoAffix') or {}).get('name')
        fa = J + f'base/meta/Affix/{a}.aff.json'
        st = load(fa).get('arStaticValues', []) if a and os.path.exists(fa) else []
        tiers.append((t.get('nRequired', 0), a, st))
    conjuntos[s] = tiers
print(len(itens), 'itens (únicos e talismãs) ·', len(conjuntos), 'conjuntos')
MANTER_CONJ = len(conjuntos) < 10
if MANTER_CONJ: print('::warning::conjuntos não lidos (formato novo do jogo); mantendo os anteriores')
if MANTER_CONJ:
    _a = json.load(open(os.path.join(REPO, 'data', 'arvores.json'), encoding='utf-8'))
    if 'conjuntos' not in _a.get('pendente', []):
        _a.setdefault('pendente', []).append('conjuntos')
        if _a.get('jogo_novo') is None: _a['jogo_novo'] = _a.get('jogo')
        json.dump(_a, open(os.path.join(REPO, 'data', 'arvores.json'), 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':'))

def stl(pasta, nome):
    f = pasta + nome + '.stl.json'
    if not os.path.exists(f): return {}
    try: return {e['szLabel']: e['szText'] for e in load(f).get('arStrings', [])}
    except Exception: return {}

for L in LANGS:
    pasta = J + f'{L}_Text/meta/StringList/'
    if not os.path.isdir(pasta):
        print(L, 'sem textos'); continue
    idioma(L)
    f = os.path.join(REPO, 'data', f'{L}.json')
    d = load(f)
    u = d.setdefault('u', {})
    tem = set()
    for k in u: tem.update(k.split(';'))
    novos = 0
    chave = {}
    for k in u:
        for x in k.split(';'): chave[x] = k
    corrigidos = 0
    for iid in itens:
        nm = stl(pasta, 'Item_' + iid).get('Name')
        if not nm: continue
        nm = re.sub(r'^[#\s]+', '', limpar(nm))
        k = chave.get(iid)
        if k is None:
            novos += 1; u[iid] = [nm, '']; chave[iid] = iid; continue
        if u[k][0] == nm: continue
        # o nome do jogo manda: tira o item do grupo com nome errado e guarda com o nome certo
        desc = u[k][1]
        resto = [x for x in k.split(';') if x != iid]
        if resto:
            u[';'.join(resto)] = u.pop(k)
            for x in resto: chave[x] = ';'.join(resto)
        else:
            u.pop(k)
        u[iid] = [nm, desc]; chave[iid] = iid; corrigidos += 1
    print(L, corrigidos, 'nomes corrigidos pelo jogo')
    if MANTER_CONJ:
        json.dump(d, open(f, 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':'))
        print(L, novos, 'itens novos · conjuntos mantidos'); continue
    d['ci'] = {i: s for i, s in itens.items() if s in conjuntos}
    cs = {}
    for s, tiers in conjuntos.items():
        nome = re.sub(r'^[#\s]+', '', limpar(stl(pasta, 'SetItemBonus_' + s).get('Name', ''))) or s
        bon = []
        for n, a, st in tiers:
            txt = stl(pasta, 'Affix_' + a).get('Desc', '') if a else ''
            bon.append([n, limpar(txt, Ctx(static=st))])
        cs[s] = [nome, bon]
    d['cs'] = cs
    json.dump(d, open(f, 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':'))
    ex = cs.get('Talisman_Warlock_05', ['', []])
    print(L, novos, 'itens novos ·', len(cs), 'conjuntos · ex.:', ex[0], '|', (ex[1][0][1][:90] if ex[1] else ''))
