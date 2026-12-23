"""Gera data/arvores.json (árvores de habilidades das 8 classes) e acrescenta os nomes das
habilidades em inglês, português e chinês (chave "k") nos arquivos data/<idioma>.json.

Fontes:
  - DiabloTools/d4data (dados extraídos do jogo, JSON): SkillKit, SkillTreeRewards, Power, StringList (inglês)
  - josdemmers/Diablo4Companion (MIT): Affixes.<idioma>.json, de onde saem os nomes traduzidos das habilidades
    (afixos "+# para <habilidade>").

Uso: python3 tools/gerar_arvores.py <pasta d4data> <pasta Diablo4Companion/Data>
"""
import json, os, re, sys

D4 = sys.argv[1].rstrip('/') + '/json/'
CP = (sys.argv[2].rstrip('/') + '/') if len(sys.argv) > 2 else ''
REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
LANGS = ['enUS', 'ptBR', 'zhCN']  # inglês, português e chinês (os idiomas dos guias)
KITS = {'Barbarian': 'Barbarian', 'Druid': 'Druid', 'Necromancer': 'Necromancer', 'Paladin_NEW': 'Paladin',
        'Rogue': 'Rogue', 'Sorcerer': 'Sorcerer', 'Spiritborn': 'Spiritborn', 'Warlock': 'Warlock'}

def load(p): return json.load(open(p, encoding='utf-8'))

R = load(D4 + 'base/meta/GameBalance/SkillTreeRewards.gam.json')
if 'err' in R and os.path.exists(D4 + '../rewards_anterior.json'):
    print('conversor não leu as recompensas novas; usando as da versão anterior publicada pela DiabloTools')
    R = load(D4 + '../rewards_anterior.json')
def _entradas(o):
    # acha as recompensas em qualquer formato (o patch 3.3.0 mudou a estrutura do arquivo)
    if isinstance(o, dict):
        h = o.get('tHeader')
        if isinstance(h, dict) and h.get('szName') and 'eType' in o:
            yield o
        for v in o.values(): yield from _entradas(v)
    elif isinstance(o, list):
        for v in o: yield from _entradas(v)
REW = {e['tHeader']['szName']: e for e in _entradas(R)}
print('recompensas da árvore:', len(REW), '· chaves do arquivo:', list(R.keys())[:8])
if 'err' in R: print('erro do conversor:', str(R['err'])[:600])
if len(REW) < 500: raise SystemExit('poucas recompensas: o formato do arquivo mudou')

def strings(power):
    f = D4 + f'enUS_Text/meta/StringList/Power_{power}.stl.json'
    return {e['szLabel']: e['szText'] for e in load(f)['arStrings']} if os.path.exists(f) else {}

def mods(power):
    f = D4 + f'base/meta/Power/{power}.pow.json'
    if not os.path.exists(f): return {}
    return {m['szName']: m['dwModId'] for m in load(f).get('arMods', [])}

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from d4texto import Ctx, limpar as limpar_ctx, idioma
idioma('enUS')

cache = {}
def tags(p):
    """Categoria e marcadores da habilidade (Central, Defensiva, Abismo...), usados para somar
    os níveis que os itens dão ("+2 em Habilidades Centrais")."""
    f = D4 + f'base/meta/Power/{p}.pow.json'
    if not os.path.exists(f): return []
    d = load(f); out = []
    for t in [d.get('tPrimaryTag')] + list(d.get('arSkillTags') or []):
        if not t or t.get('bSearchOnly'): continue
        nm = ((t.get('gbidSkillTag') or {}).get('name') or '')
        m = re.match(r'Skill_(?:Primary_)?([A-Za-z_]+)$', nm)
        tg = m.group(1).replace('_', '') if m else None
        if tg and tg not in out: out.append(tg)
    return out

def power(p):
    if p not in cache:
        S = strings(p)
        f = D4 + f'base/meta/Power/{p}.pow.json'
        cache[p] = (S, mods(p), Ctx(load(f)) if os.path.exists(f) else Ctx())
    return cache[p]

out = {'jogo': open(D4 + '../buildVersion.txt').read().strip() if os.path.exists(D4 + '../buildVersion.txt') else '', 'classes': {}}
todos_nomes = set()
for kit, cls in KITS.items():
    d = load(D4 + f'base/meta/SkillKit/{kit}.skl.json')
    nodes = []
    for n in d['arNodes']:
        g = (n.get('gbidReward') or {}).get('name')
        r = REW.get(g)
        e = {'i': n['dwID'], 'x': round(n['vPosition']['x']), 'y': round(n['vPosition']['y'])}
        if n.get('nExclusiveGroupId', -1) != -1: e['ex'] = n['nExclusiveGroupId']
        if r:
            p = (r.get('snoPower') or {}).get('name') or ''
            S, M, CX = power(p) if p else ({}, {}, Ctx())
            e['p'] = p
            e['m'] = r.get('dwMaxTalentRanks', 1)
            if r['eType'] == 0:
                e['t'] = 's'; e['n'] = S.get('name', p); e['d'] = limpar_ctx(S.get('desc', ''), CX)
                tg = tags(p)
                if tg: e['tg'] = tg
                todos_nomes.add(e['n'])
            else:
                mid = M.get(r.get('szPowerMod'))
                e['t'] = 'm'
                if mid is not None: e['mi'] = mid
                e['n'] = (S.get(f'Mod{mid}_Name') if mid is not None else '') or g
                e['d'] = limpar_ctx(S.get(f'Mod{mid}_Description', ''), CX, base=False) if mid is not None else ''
        else:
            e['t'] = 'g'
        nodes.append(e)
    edges = [[c['dwSourceId'], c['dwDestinationId']] for c in d['arConnections']]
    # nomes de todas as habilidades ativas da classe (inclui as que não estão na árvore, ex.: demônio do Fragmento)
    ativos = {}
    for a in d.get('arActiveSkillEntries', []):
        p = (a.get('snoPower') or {}).get('name')
        if p:
            nm = power(p)[0].get('name')
            if nm: ativos[p] = nm; todos_nomes.add(nm)
    out['classes'][cls] = {'nodes': nodes, 'edges': edges, 'ativos': ativos}
    print(cls, len(nodes), 'nós', len(edges), 'ligações', len(ativos), 'ativas')

# ---------- Planos de Guerra (Bênçãos de Tyrael): uma árvore por atividade ----------
PLANOS = ['Warplans_General', 'Warplans_Whispers', 'Warplans_NightmareDungeons', 'Warplans_Helltide', 'Warplans_Undercity',
          'Warplans_BossLair', 'Warplans_InfernalHordes', 'Warplans_Pit', 'Warplans_Seasonal_General']
WREW = {}
_wf = D4 + 'base/meta/GameBalance/Warplans_SkillTreeRewards.gam.json'
if os.path.exists(_wf):
    try: WREW = {e['tHeader']['szName']: e for e in _entradas(load(_wf))}
    except Exception as er: print('recompensas dos Planos de Guerra não lidas:', er)
out['planos'] = {}
for kit in PLANOS:
    f = D4 + f'base/meta/SkillKit/{kit}.skl.json'
    if not os.path.exists(f): continue
    try: d = load(f)
    except Exception: continue
    nodes = []
    for n in d.get('arNodes') or []:
        g = (n.get('gbidReward') or {}).get('name')
        r = WREW.get(g) or REW.get(g)
        e = {'i': n['dwID'], 'x': round(n['vPosition']['x']), 'y': round(n['vPosition']['y'])}
        if n.get('nExclusiveGroupId', -1) != -1: e['ex'] = n['nExclusiveGroupId']
        p = (r.get('snoPower') or {}).get('name') if r else ''
        if p:
            S, M, CX = power(p)
            e['t'] = 'w'; e['p'] = p; e['m'] = r.get('dwMaxTalentRanks', 1)
            e['n'] = S.get('name', p); e['d'] = limpar_ctx(S.get('desc', ''), CX)
        else:
            e['t'] = 'g'
        nodes.append(e)
    edges = [[c['dwSourceId'], c['dwDestinationId']] for c in d.get('arConnections') or []]
    if sum(1 for x in nodes if x['t'] == 'w') >= 5:
        out['planos'][kit] = {'nodes': nodes, 'edges': edges}
print('Planos de Guerra:', ', '.join(f"{k} {sum(1 for x in v['nodes'] if x['t'] == 'w')}" for k, v in out['planos'].items()) or 'nenhum')

ANT = os.path.join(REPO, 'data', 'arvores.json')
if os.path.exists(ANT):
    velho = load(ANT)
    for k, v in (velho.get('planos') or {}).items():
        if k not in out['planos']: out['planos'][k] = v
    if 'paragon' in velho and 'paragon' not in out: out['paragon'] = velho['paragon']
    if 'filtro' in velho and 'filtro' not in out: out['filtro'] = velho['filtro']
    if 'craft' in velho and 'craft' not in out: out['craft'] = velho['craft']
    for cls, t in list(out['classes'].items()):
        hab = sum(1 for n in t['nodes'] if n['t'] == 's'); mods_ = sum(1 for n in t['nodes'] if n['t'] == 'm')
        vt = velho.get('classes', {}).get(cls)
        if vt and (hab < 12 or mods_ < 60):
            print(f'{cls}: árvore nova incompleta ({hab} habilidades, {mods_} modificadores); mantendo a anterior')
            out['classes'][cls] = vt
            out.setdefault('pendente', []).append(cls)
    if out.get('pendente'):
        # guarda a versão anterior: o fluxo tenta de novo até o conversor ler o formato novo
        out['jogo_novo'] = out['jogo']; out['jogo'] = velho.get('jogo', '')
json.dump(out, open(os.path.join(REPO, 'data', 'arvores.json'), 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':'))
print('arvores.json', os.path.getsize(os.path.join(REPO, 'data', 'arvores.json')) // 1024, 'KB')

# ---------- nomes traduzidos das habilidades (afixos "+# para X") ----------
if not CP:
    print('sem a pasta do Diablo4Companion: mantendo a chave "k" atual'); sys.exit(0)
A = {l: {x['IdSno']: x for x in load(CP + f'Affixes.{l}.json')} for l in LANGS}
en = A['enUS']
cand = [k for k, v in en.items() if re.search(r'SkillRankBonus', v['IdName']) and not re.search(r'Category|Generic|All', v['IdName']) and v['Description'].startswith('+# to ')]
LIMPA = {}
for l in LANGS:
    ts = [A[l][k]['Description'] for k in cand if k in A[l]]
    pre = os.path.commonprefix(ts); suf = os.path.commonprefix([t[::-1] for t in ts])[::-1]
    nomes = {}
    for k in cand:
        if k not in A[l]: continue
        t = A[l][k]['Description']
        nm = t[len(pre):len(t) - len(suf) if suf else None].strip()
        for a, b in LIMPA.get(l, []): nm = re.sub(a, b, nm).strip()
        ingles = en[k]['Description'][6:].strip()
        if ingles in todos_nomes and nm: nomes[ingles] = nm
    f = os.path.join(REPO, 'data', f'{l}.json')
    dd = load(f); dd['k'] = nomes
    json.dump(dd, open(f, 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':'))
    amostra = [nomes.get(x) for x in ['Command Fallen', 'Fire Bolt', 'Sigil of Summons']]
    print(l, len(nomes), 'nomes', amostra)
