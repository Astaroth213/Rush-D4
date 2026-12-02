"""Gera o Paragon para o desenho dos tabuleiros.

- data/arvores.json, chave "paragon": em cada tabuleiro, qual nó fica em cada casa (grade 21x21; a casa é
  linha*21+coluna, o mesmo número que a Maxroll e o Infinity Builds usam) e, em cada nó,
  o tipo (comum, mágico, raro, lendário, portal, engaste de glifo, início).
- data/<idioma>.json, chave "pg": nome do nó, linhas de bônus com os valores, bônus extra
  do raro com o atributo exigido, e a descrição do nó lendário.

Entrada: a pasta json/ do parse.js da DiabloTools/d4data (base/meta/ParagonBoard,
ParagonNode, ParagonThreshold, Power/Paragon_*, GameBalance/AttributeFormulas e as
StringList ParagonNode_*, Power_Paragon_* e AttributeDescriptions de cada idioma).
Uso: python3 tools/gerar_paragon.py <pasta json>
"""
import glob, json, os, re, sys
sys.path.insert(0, os.path.dirname(__file__))
from d4texto import Ctx, limpar, idioma, _num

J = sys.argv[1].rstrip('/') + '/'
DATA = os.path.join(os.path.dirname(__file__), '..', 'data')
LANGS = ['deDE', 'enUS', 'esES', 'esMX', 'frFR', 'itIT', 'jaJP', 'koKR', 'plPL', 'ptBR', 'ruRU', 'trTR', 'zhCN', 'zhTW']
RAR = {0: 'n', 1: 'n', 2: 'm', 3: 'r', 4: 'l'}
DMG = {0: 'Physical', 1: 'Fire', 2: 'Lightning', 3: 'Cold', 4: 'Poison', 5: 'Shadow', 6: 'Holy'}
DOT = {0: 'Bleeding', 1: 'Burning', 2: 'Shocked', 3: 'Chilled', 4: 'Poisoned', 5: 'Shadow'}
RES = {0: 'Mana', 1: 'Fury', 2: 'Spirit', 3: 'Energy', 4: 'Essence', 9: 'Vigor'}


def ler(p):
    with open(p, encoding='utf-8') as f:
        return json.load(f)


def nome(p):
    return os.path.basename(p).split('.')[0]


# ---------- valores das fórmulas
formulas = {}
for f in glob.glob(J + 'base/meta/GameBalance/AttributeFormulas.gam.json'):
    s = json.dumps(ler(f))
    for e in re.finditer(r'"szName": "([^"]+)", "gbid": null, "szNameGBIDHash": \d+\}, "arRanges": \[(.*?)\]\}', s):
        m = re.search(r'"tFormula": \{"value": "([^"]*)"', e.group(2))
        if m: formulas[e.group(1)] = m.group(1)


# multiplicadores do Paragon (globals.glo); a fórmula chama a função pelo número no código compilado
import base64, struct
MULT = None
for f in glob.glob(J + 'base/meta/Global/globals.glo.json'):
    m = re.search(r'"arParagonPowerBudgetMultiplier": \[([^\]]*)\]', open(f, encoding='utf-8').read())
    if m: MULT = [float(x) for x in m.group(1).split(',')]
ANT = os.path.join(DATA, 'arvores.json')
# versão anterior do Paragon: a do arquivo atual ou, se o gerador das árvores refez o arquivo sem ele, a cópia guardada antes
def _anterior():
    for c in (ANT, os.environ.get('ARVORES_ANTIGO', '/tmp/arvores_antigo.json')):
        if c and os.path.exists(c):
            p = ler(c).get('paragon')
            if p: return p
    return {}
PANT = _anterior()
if MULT is None: MULT = PANT.get('mult')
FUNC = {}
for f in glob.glob(J + 'base/meta/GameBalance/AttributeFormulas.gam.json'):
    for m in re.finditer(r'"value": "([^"]*?ParagonPowerBudgetMultiplier(\w+)\(\)[^"]*)", "compiled": "([^"]+)"', json.dumps(ler(f))):
        b = base64.b64decode(m.group(3)); ints = [struct.unpack('<i', b[k:k + 4])[0] for k in range(0, len(b) - 3, 4)]
        for k in range(len(ints) - 2):
            if ints[k] == 1 and ints[k + 2] == 13 and 80 <= ints[k + 1] <= 120: FUNC[m.group(2)] = ints[k + 1]
BASE_ID = 90  # o primeiro número de função do Paragon aponta para a posição 0 da lista


def valor(a):
    g = (a.get('gbidFormula') or {}).get('name')
    txt = formulas.get(g) if g else None
    if txt is None: txt = (a.get('szAttributeFormula') or {}).get('value') or ''
    def fn(m):
        i = FUNC.get(m.group(1))
        if MULT is None or i is None or not 0 <= i - BASE_ID < len(MULT): return 'None'
        return repr(MULT[i - BASE_ID])
    txt = re.sub(r'ParagonPowerBudgetMultiplier(\w+)\(\)', fn, txt or '')
    try:
        return float(eval(txt, {'__builtins__': {}}, {})) if re.fullmatch(r'[0-9.+\-*/() ]+', txt or '') else None
    except Exception:
        return None


GBID = {}
if os.path.exists(J + 'GBID.json'):
    for grp in ler(J + 'GBID.json').values():
        for h, ns in grp.items():
            if ns: GBID[int(h)] = ns[0]
            if ns and int(h) >= 2**31: GBID[int(h) - 2**32] = ns[0]

# ---------- nós (os que o jogo novo não deixou ler voltam da versão anterior)
ANTES = PANT.get('nodes') or {}
nodes = {}
reaproveitados = []
for f in glob.glob(J + 'base/meta/ParagonNode/*.pgn.json'):
    n = nome(f)
    if 'Bad Data' in n: continue
    d = ler(f)
    if 'ptAttributes' not in d and 'bIsGate' not in d:
        # a extração falhou: tenta o arquivo já convertido pela d4data
        rp = os.path.join(os.environ.get('PARAGON_REPO', '/tmp/pgn_repo'), os.path.basename(f))
        if os.path.exists(rp):
            d2 = ler(rp)
            if 'ptAttributes' in d2: d = d2; print('nó lido da d4data:', n)
    if 'ptAttributes' not in d and 'bIsGate' not in d:
        o = ANTES.get(n)
        if o and 'a' in o:
            nodes[n] = {'r': o['r'], 'a': o['a'], 'b': o.get('b', []), 'th': [o.get('ta', '')] + (o.get('th') or [None, None]), 'pw': o.get('pw')}
            reaproveitados.append(n)
        continue
    r = RAR.get(d.get('eRarityOverride', 0), 'n')
    if d.get('bIsGate'): r = 'g'
    elif d.get('bHasSocket'): r = 's'
    elif n.startswith('StartNode'): r = 'i'
    at = []
    for a in d.get('ptAttributes') or []:
        at.append([a.get('__eAttribute_name__') or '', a.get('nParam', -1), valor(a)])
    th = None
    for t in d.get('arThresholdSelector') or []:
        tf = J + 'base/meta/ParagonThreshold/' + t['name'] + '.pth.json'
        if os.path.exists(tf):
            e = (ler(tf).get('ptThresholds') or [{}])[0]
            attr = ((e.get('tThresholdAttribute') or {}).get('__eAttribute_name__') or '').replace('_Total', '_Core')
            fm = ((e.get('tThresholdValueFormula') or {}).get('value') or '')
            m = re.fullmatch(r'\s*(\d+)\s*\+\s*\(\s*(\d+)\s*\*\s*ParagonBoardEquipIndex\s*\)\s*', fm)
            th = [attr, int(m.group(1)), int(m.group(2))] if m else [attr, None, None]
        break
    pw = (d.get('snoPassivePower') or {}).get('name')
    nodes[n] = {'r': r, 'a': at, 'b': d.get('ptBonusAttributeIndices') or [], 'th': th, 'pw': pw}

# nós que nem viraram arquivo no jogo novo (erro na conversão): também voltam da versão anterior
for n, o in ANTES.items():
    if n not in nodes and 'a' in o:
        nodes[n] = {'r': o['r'], 'a': o['a'], 'b': o.get('b', []), 'th': [o.get('ta', '')] + (o.get('th') or [None, None]), 'pw': o.get('pw')}
        reaproveitados.append(n)

# ---------- tabuleiros
BANTES = PANT.get('boards') or {}
boards = {}
for f in glob.glob(J + 'base/meta/ParagonBoard/*.pbd.json'):
    b = nome(f)
    if 'Bad Data' in b: continue
    d = ler(f)
    w = d.get('nWidth') or 21
    c = {}
    for i, e in enumerate(d.get('arEntries') or []):
        if e and e.get('name') in nodes: c[str(i)] = e['name']
    if c: boards[b] = {'w': w, 'c': c}
for b, o in BANTES.items():
    if b not in boards: boards[b] = o; print('tabuleiro da versão anterior:', b)
    else:
        for k, n in o['c'].items():
            if k not in boards[b]['c'] and n in nodes: boards[b]['c'][k] = n

if reaproveitados: print('nós da versão anterior (formato novo ainda não lido):', len(reaproveitados), ', '.join(sorted(reaproveitados)[:20]))
usados = {n for b in boards.values() for n in b['c'].values()}
nodes = {k: v for k, v in nodes.items() if k in usados}
assert len(boards) > 50 and len(nodes) > 300, (len(boards), len(nodes))

# ---------- textos
def stl(L, arq):
    p = J + f'{L}_Text/meta/StringList/{arq}.stl.json'
    if not os.path.exists(p): return {}
    return {x['szLabel']: x['szText'] for x in ler(p).get('arStrings') or []}


def fmt_br(t, vals):
    def br(m):
        parts = m.group(1).split('|')
        ex = parts[0]
        for k, v in vals.items(): ex = ex.replace('{' + k + '}', repr(v) if v is not None else 'None')
        ex = re.sub(r'[{}]', '', ex)  # o jogo às vezes deixa uma chave sobrando, ex.: {VALUE}*100}
        f = parts[1] if len(parts) > 1 else ''
        try:
            v = None if 'None' in ex or not re.fullmatch(r'[0-9.+\-*/() eE]+', ex) else float(eval(ex, {'__builtins__': {}}, {}))
        except Exception:
            v = None
        if v is None: return '#'
        s = _num(v)
        if '%' in f: s += '%'
        if f.startswith('+') or (f.startswith('~') and v > 0): s = '+' + s
        return s
    t = re.sub(r'\[([^\]]*)\]', br, t)
    t = re.sub(r'\{/?c[^}]*\}', '', t)
    for k, v in vals.items():
        if isinstance(v, str): t = t.replace('{' + k + '}', v)
    t = re.sub(r'\{[^}]*\}', '#', t)
    return re.sub(r'\s+', ' ', t).strip()


def param_nome(attr, p):
    if p in (-1, None): return None
    if 'Dot_Type' in attr: return DOT.get(p, str(p))
    if 'Damage_Type' in attr: return DMG.get(p, str(p))
    if 'Resource' in attr: return RES.get(p, 'Resource')
    g = GBID.get(p)
    if g: return g
    return None


def linha(A, attr, p, v):
    pn = param_nome(attr, p)
    cand = []
    if pn: cand.append(attr + '#' + pn)
    cand.append(attr)
    for c in cand:
        if c in A:
            vis = pn or ''
            if pn and re.match(r'(Search|Skill_Primary|Skill|Keyword|FILTER)_', pn):
                vis = re.sub(r'^(Search|Skill_Primary|Skill|Keyword|FILTER_Flex_\w+?|FILTER)_', '', pn).replace('_', ' ')
            return fmt_br(A[c], {'VALUE': v, 'VALUE2': v, 'VALUE1': vis})
    return attr.replace('_', ' ') + (' ' + _num(v) if v is not None else '')


saida = {}
for L in LANGS:
    A = stl(L, 'AttributeDescriptions')
    if not A: continue
    idioma(L)
    pg = {}
    for n, d in nodes.items():
        nm = stl(L, 'ParagonNode_' + n).get('Name') or ''
        ls = [linha(A, a, p, v) for a, p, v in d['a']]
        base = [x for i, x in enumerate(ls) if i not in d['b']]
        bon = [x for i, x in enumerate(ls) if i in d['b']]
        desc = ''
        if d['pw']:
            S = stl(L, 'Power_' + d['pw'])
            pf = J + 'base/meta/Power/' + d['pw'] + '.pow.json'
            ctx = Ctx(ler(pf)) if os.path.exists(pf) else Ctx()
            nm = nm or S.get('name') or ''
            desc = limpar(S.get('desc') or '', ctx)
        th = ''
        if d['th'] and d['th'][0]:
            th = fmt_br(A.get(d['th'][0], d['th'][0]), {'VALUE': 0, 'VALUE2': 0, 'VALUE1': ''}).replace('+0', '').replace('0 ', '').strip()
        e = [nm, base]
        if bon or desc or th: e += [bon, th, desc]
        pg[n] = e
    saida[L] = pg

assert 'enUS' in saida and len(saida['enUS']) > 300

arv = ler(ANT)
def guardar(v):
    o = {'r': v['r'], 'a': v['a']}
    if v['b']: o['b'] = v['b']
    if v['pw']: o['pw'] = v['pw']
    if v['th'] and v['th'][0]: o['ta'] = v['th'][0]
    if v['th'] and v['th'][1] is not None: o['th'] = v['th'][1:]
    return o
arv['paragon'] = {'mult': MULT, 'boards': boards, 'nodes': {k: guardar(v) for k, v in nodes.items()}}
with open(ANT, 'w', encoding='utf-8') as f:
    json.dump(arv, f, ensure_ascii=False, separators=(',', ':'))
for L, pg in saida.items():
    p = os.path.join(DATA, L + '.json')
    if not os.path.exists(p): continue
    d = ler(p)
    d['pg'] = pg
    with open(p, 'w', encoding='utf-8') as f:
        json.dump(d, f, ensure_ascii=False, separators=(',', ':'))
print('paragon:', len(boards), 'tabuleiros,', len(nodes), 'nós; idiomas:', ', '.join(saida))
