"""Gera a chave "craft" de data/arvores.json: de qual manual de têmpera sai cada afixo temperado.

Lê base/meta/Recipe/Tempering_*.rcp (lista de afixos de cada receita) e o nome da receita em
enUS_Text/meta/StringList/Recipe_Tempering_*.stl, do projeto d4data (DiabloTools, MIT).
Saída: craft.t = {sno do afixo: [nome do manual, classe, tier]}.

Uso: python3 tools/gerar_craft.py <pasta json do d4data>
"""
import json, os, re, sys, glob
REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
D4 = sys.argv[1].rstrip('/') + '/'
t = {}
for f in sorted(glob.glob(D4 + 'base/meta/Recipe/Tempering_*.rcp.json')):
    base = os.path.basename(f).split('.')[0]
    m = re.match(r'Tempering_([A-Za-z]+)_.*?_Tier(\d)', base)
    if not m or 'PTR' in base: continue
    cls, tier = m.group(1), int(m.group(2))
    try: nome = [x['szText'] for x in json.load(open(D4 + 'enUS_Text/meta/StringList/Recipe_' + base + '.stl.json'))['arStrings'] if x['szLabel'] == 'Name'][0]
    except Exception: continue
    for a in json.load(open(f)).get('temperingData', {}).get('arTemperedAffixes', []):
        sno = (a.get('snoAffix') or {}).get('__raw__')
        if not sno: continue
        old = t.get(str(sno))
        if not old or tier > old[2]: t[str(sno)] = [nome, cls, tier]
p = os.path.join(REPO, 'data', 'arvores.json')
A = json.load(open(p, encoding='utf-8'))
A['craft'] = {'t': t}
json.dump(A, open(p, 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':'))
print('craft:', len(t), 'afixos temperados ·', len({v[0] for v in t.values()}), 'manuais')
