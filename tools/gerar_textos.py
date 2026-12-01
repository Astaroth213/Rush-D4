"""Grava em data/<idioma>.json (chave "kt") os nomes e descrições das habilidades e dos
modificadores da árvore, no idioma do jogo.

Entrada: a pasta json/ gerada pelo parse.js da DiabloTools/d4data a partir dos arquivos
<idioma>_Text/meta/StringList/Power_*.stl baixados da rede da Blizzard (veja .github/workflows/textos.yml).

kt = { "<Power>": { "n": nome, "d": descrição, "m": { "<dwModId>": [nome, descrição] } } }

Uso: python3 tools/gerar_textos.py <pasta json>
"""
import json, os, re, sys
J = sys.argv[1].rstrip('/') + '/'
REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
LANGS = ['deDE', 'enUS', 'esES', 'esMX', 'frFR', 'itIT', 'jaJP', 'koKR', 'plPL', 'ptBR', 'ruRU', 'trTR', 'zhCN', 'zhTW']

def limpar(t):
    if not t: return ''
    t = t.replace('\r', '')
    t = re.sub(r'\{if:[^}]*\}.*?\{/if\}', '', t, flags=re.S)
    t = re.sub(r'\{icon:[^}]*\}', '•', t)
    t = re.sub(r'\[[^\]]*\]', '#', t)
    t = re.sub(r'\{(payload|SF_|dot|Combat|Buff|Script|Mod|Power|Attribute)[^}]*\}', '#', t)
    t = re.sub(r'\|\d*([^:|;]+):([^;]+);', r'\2', t)
    t = re.sub(r'\{/?c[^}]*\}', '', t)
    t = re.sub(r'\{[^}]*\}', '', t)
    t = re.sub(r'#(\s*#)+', '#', t)
    t = re.sub(r'[ \t]+', ' ', t)
    t = re.sub(r'\n\s*\n+', '\n', t).strip()
    return t[:900]

arv = json.load(open(os.path.join(REPO, 'data', 'arvores.json'), encoding='utf-8'))
powers = set()
mods = {}
for c in arv['classes'].values():
    for n in c['nodes']:
        if n.get('p'): powers.add(n['p'])
        if n.get('t') == 'm' and 'mi' in n: mods.setdefault(n['p'], set()).add(n['mi'])
    powers.update(c['ativos'].keys())

for L in LANGS:
    pasta = J + f'{L}_Text/meta/StringList/'
    if not os.path.isdir(pasta):
        print(L, 'sem pasta', pasta); continue
    kt = {}
    for p in sorted(powers):
        f = pasta + f'Power_{p}.stl.json'
        if not os.path.exists(f): continue
        S = {e['szLabel']: e['szText'] for e in json.load(open(f, encoding='utf-8')).get('arStrings', [])}
        o = {}
        if S.get('name'): o['n'] = S['name']
        if S.get('desc'): o['d'] = limpar(S['desc'])
        m = {}
        for mi in sorted(mods.get(p, [])):
            nm = S.get(f'Mod{mi}_Name'); ds = S.get(f'Mod{mi}_Description')
            if nm or ds: m[str(mi)] = [nm or '', limpar(ds or '')]
        if m: o['m'] = m
        if o: kt[p] = o
    f = os.path.join(REPO, 'data', f'{L}.json')
    d = json.load(open(f, encoding='utf-8')); d['kt'] = kt
    json.dump(d, open(f, 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':'))
    lun = kt.get('Warlock_Summon_Lunatic', {})
    print(L, len(kt), 'habilidades ·', sum(len(v.get('m', {})) for v in kt.values()), 'modificadores · ex.:', lun.get('n'), (lun.get('m') or {}).get('0', [''])[0])
