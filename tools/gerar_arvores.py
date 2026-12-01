"""Gera data/arvores.json (árvores de habilidades das 8 classes) e acrescenta os nomes das
habilidades em 14 idiomas (chave "k") nos arquivos data/<idioma>.json.

Fontes:
  - DiabloTools/d4data (dados extraídos do jogo, JSON): SkillKit, SkillTreeRewards, Power, StringList (inglês)
  - josdemmers/Diablo4Companion (MIT): Affixes.<idioma>.json, de onde saem os nomes traduzidos das habilidades
    (afixos "+# para <habilidade>").

Uso: python3 tools/gerar_arvores.py <pasta d4data> <pasta Diablo4Companion/Data>
"""
import json, os, re, sys

D4 = sys.argv[1].rstrip('/') + '/json/'
CP = sys.argv[2].rstrip('/') + '/'
REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
LANGS = ['deDE', 'enUS', 'esES', 'esMX', 'frFR', 'itIT', 'jaJP', 'koKR', 'plPL', 'ptBR', 'ruRU', 'trTR', 'zhCN', 'zhTW']
KITS = {'Barbarian': 'Barbarian', 'Druid': 'Druid', 'Necromancer': 'Necromancer', 'Paladin_NEW': 'Paladin',
        'Rogue': 'Rogue', 'Sorcerer': 'Sorcerer', 'Spiritborn': 'Spiritborn', 'Warlock': 'Warlock'}

def load(p): return json.load(open(p, encoding='utf-8'))

R = load(D4 + 'base/meta/GameBalance/SkillTreeRewards.gam.json')
REW = {e['tHeader']['szName']: e for t in R['ptData'] for e in t.get('tEntries', [])}

def strings(power):
    f = D4 + f'enUS_Text/meta/StringList/Power_{power}.stl.json'
    return {e['szLabel']: e['szText'] for e in load(f)['arStrings']} if os.path.exists(f) else {}

def mods(power):
    f = D4 + f'base/meta/Power/{power}.pow.json'
    if not os.path.exists(f): return {}
    return {m['szName']: m['dwModId'] for m in load(f).get('arMods', [])}

def limpar(t):
    """Texto do jogo -> texto simples para a dica ao passar o mouse."""
    if not t: return ''
    t = t.replace('\r', '')
    t = re.sub(r'\{if:[^}]*\}.*?\{/if\}', '', t, flags=re.S)
    t = re.sub(r'\{icon:[^}]*\}', '•', t)
    t = re.sub(r'\[[^\]]*\]', '#', t)                      # [{SF_11}|1|] etc.
    t = re.sub(r'\{(payload|SF_|dot|Combat|Buff|Script|Mod|Power|Attribute)[^}]*\}', '#', t)
    t = re.sub(r'\|\d*([^:|;]+):([^;]+);', r'\2', t)       # |4second:seconds; -> seconds
    t = re.sub(r'\{/?c[^}]*\}', '', t)                     # {c_number} {/c} {c_label}
    t = re.sub(r'\{[^}]*\}', '', t)
    t = re.sub(r'#(\s*#)+', '#', t)
    t = re.sub(r'[ \t]+', ' ', t)
    t = re.sub(r'\n\s*\n+', '\n', t).strip()
    return t[:900]

cache = {}
def power(p):
    if p not in cache:
        S = strings(p)
        cache[p] = (S, mods(p))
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
            S, M = power(p) if p else ({}, {})
            e['p'] = p
            e['m'] = r.get('dwMaxTalentRanks', 1)
            if r['eType'] == 0:
                e['t'] = 's'; e['n'] = S.get('name', p); e['d'] = limpar(S.get('desc', ''))
                todos_nomes.add(e['n'])
            else:
                mid = M.get(r.get('szPowerMod'))
                e['t'] = 'm'
                if mid is not None: e['mi'] = mid
                e['n'] = (S.get(f'Mod{mid}_Name') if mid is not None else '') or g
                e['d'] = limpar(S.get(f'Mod{mid}_Description', '')) if mid is not None else ''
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

json.dump(out, open(os.path.join(REPO, 'data', 'arvores.json'), 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':'))
print('arvores.json', os.path.getsize(os.path.join(REPO, 'data', 'arvores.json')) // 1024, 'KB')

# ---------- nomes traduzidos das habilidades (afixos "+# para X") ----------
A = {l: {x['IdSno']: x for x in load(CP + f'Affixes.{l}.json')} for l in LANGS}
en = A['enUS']
cand = [k for k, v in en.items() if re.search(r'SkillRankBonus', v['IdName']) and not re.search(r'Category|Generic|All', v['IdName']) and v['Description'].startswith('+# to ')]
LIMPA = {
    'frFR': [(r"^(à l'|à la |à |au |aux )", '')],
    'plPL': [(r'^:\s*', '')],
    'ruRU': [(r':?\s*\+#.*$', '')],
    'trTR': [(r'\s+için$', '')],
    'itIT': [(r':$', '')],
}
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
