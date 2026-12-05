"""Grava em data/<idioma>.json a chave "cx": onde cada aspecto do Codex de Poder é liberado.

  cx : { "<id do aspecto>": [[masmorra, região], ...] }   (nomes no idioma do arquivo)
       lista vazia [] = o jogo marca o aspecto como "cai no mundo" (não sai de masmorra)
       "j"  = prêmio antigo da Jornada da Temporada (não sai de masmorra)
       "m"  = o jogo diz que sai de masmorra, mas não diz qual

De onde vem:
  - dados do jogo (DiabloTools/d4data, pasta json/):
      base/meta/TrackedReward/TR_ASP_<Região>_<Masmorra>.trd  -> o aspecto que a masmorra dá ao ser completada
      base/meta/TrackedReward/*.trd (todos)                   -> origem de cada aspecto (0 = mundo, 2 = masmorra);
                                                                 os aspectos novos (_x2) têm arquivos sem o prefixo TR_ASP_
      base/meta/Aspect/*.asp                                 -> o id do aspecto (o mesmo de data/<idioma>.json "a")
      <idioma>_Text/meta/StringList/World_DGN_*.stl, Zone_*.stl -> nomes oficiais das masmorras e regiões
    Isso cobre as 5 regiões do jogo base (Picos Partidos, Estepes Secas, Scosglen, Hawezar, Kehjistan).
  - Nahantu: o jogo diz QUAIS aspectos saem das masmorras de Nahantu (TR_ASP_Spiritborn_*, origem "masmorra"),
    mas não de qual masmorra. A ligação masmorra -> aspecto vem dos guias (Powerpyx, The Nerd Stash) e só entra
    quando o aspecto do guia está na lista do jogo. Vile Hive e Putrescent Larder ficaram de fora: o aspecto
    que os guias apontam não está mais na lista do jogo.
  - Skovos: nenhuma fonte liga as masmorras de Skovos a aspectos; ficam de fora.

Uso: python3 tools/gerar_codex.py <pasta json da d4data>
"""
import json, os, re, sys
J = sys.argv[1].rstrip('/') + '/'
REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
LANGS = ['enUS', 'ptBR', 'zhCN']  # inglês, português e chinês (os idiomas dos guias)
load = lambda f: json.load(open(f, encoding='utf-8'))

REGIAO = {'Frac': 'Fractured_Peaks', 'Hawe': 'Hawezar', 'Kehj': 'Kehjistan', 'Scos': 'Scosglen', 'Step': 'Dry_Steppes', 'Naha': 'Nahantu'}
# Nahantu (dos guias, conferido com a lista de aspectos de masmorra do jogo): masmorra -> nome do aspecto em inglês
NAHANTU = {
    'CavesofKutokue': "Bruiser's", 'SkatsimiFane': 'of Apprehension', 'FaraiCliffs': 'of Kinetic Suppression',
    'SleeplessHollow': 'of Deflection', 'ForgottenRemains': "Tormentor's", 'RuinedWild': 'of Turbulence',
    'BeastGraveyard': 'of Momentum', 'HallowedStones': 'of Pestilence', 'UlarianSepulcher': "Fell Soothsayer's",
    'RazaksDescent': 'Bristleback', 'IronCenotaph': 'of Bristling Vengeance', 'MurmuringSpiral': "Reaper's",
    'RemnantsofRage': 'Unrelenting', 'HierophantPyre': 'of Wild Claws', 'ForgeofMalice': 'Rebounding',
    'SeethingUnderpass': 'of Haste', 'FeedingGrounds': 'of Tenacity', 'BetrayedTomb': 'Insatiable',
}

def pasta(*p):
    d = J + '/'.join(p)
    return d if os.path.isdir(d) else None

ASP, TR = pasta('base/meta/Aspect'), pasta('base/meta/TrackedReward')
if not ASP or not TR: sys.exit('faltam base/meta/Aspect ou base/meta/TrackedReward')
aspecto = {}  # sno do aspecto -> id do afixo (chave "a")
arq = {}      # id do afixo -> nome do arquivo (para ligar a versão nova _x2 à antiga)
for f in os.listdir(ASP):
    try: j = load(os.path.join(ASP, f))
    except Exception: continue
    if j.get('snoAffix'):
        aspecto[j['__snoID__']] = str(j['snoAffix']['__raw__'])
        arq[str(j['snoAffix']['__raw__'])] = f.lower().split('.')[0]
porArq = {v: k for k, v in arq.items()}

EN = load(os.path.join(REPO, 'data', 'enUS.json'))['a']
liga = []        # (id do aspecto, mundo da masmorra, região)
de_masmorra, do_mundo, jornada = set(), set(), set()
for f in sorted(os.listdir(TR)):
    try: j = load(os.path.join(TR, f))
    except Exception: continue
    a = aspecto.get((j.get('snoAspect') or {}).get('__raw__'))
    if not a: continue
    if j.get('eSource') == 0: do_mundo.add(a); continue   # 0 = cai no mundo
    if j.get('eSource') == 4: jornada.add(a); continue    # 4 = prêmio da Jornada da Temporada
    if j.get('eSource') != 2: continue                    # 2 = recompensa de masmorra
    de_masmorra.add(a)
    m = re.match(r'TR_ASP_(Frac|Hawe|Kehj|Scos|Step)_(.+)\.trd\.json$', f)
    if m and a in EN: liga.append((a, f'DGN_{m.group(1)}_{m.group(2)}', REGIAO[m.group(1)]))
porNome = {}
for k, v in EN.items(): porNome.setdefault(v[0], []).append(k)
for dg, nome in NAHANTU.items():
    ks = [k for k in porNome.get(nome, []) if k in de_masmorra]
    if len(ks) == 1: liga.append((ks[0], f'DGN_Naha_{dg}', 'Nahantu'))
    else: print('::warning::Nahantu: aspecto não achado na lista do jogo:', dg, nome)
print(len(de_masmorra), 'aspectos de masmorra no jogo ·', len(liga), 'ligados a uma masmorra com nome no programa')
if len(liga) < 80: sys.exit('poucas ligações; mantendo os dados anteriores')

def stl(L, nome):
    f = J + f'{L}_Text/meta/StringList/{nome}.stl.json'
    if not os.path.exists(f): return None
    try: return {e['szLabel']: e['szText'] for e in load(f).get('arStrings', [])}.get('Name')
    except Exception: return None

for L in LANGS:
    f = os.path.join(REPO, 'data', f'{L}.json')
    d = load(f)
    cx, sem = {}, 0
    for a, mundo, reg in liga:
        dn = stl(L, 'World_' + mundo) or stl('enUS', 'World_' + mundo)
        rn = stl(L, 'Zone_' + reg) or stl('enUS', 'Zone_' + reg) or reg.replace('_', ' ')
        if not stl(L, 'World_' + mundo): sem += 1
        if not dn: continue
        par = [dn.strip(), rn.strip()]
        if par not in cx.setdefault(a, []): cx[a].append(par)
    velho = d.get('cx') or {}
    if L != 'enUS' and sem > len(liga) // 2 and any(v and v != cx_en.get(k) for k, v in velho.items()):
        # sem os textos deste idioma: guarda os nomes traduzidos de antes (os que ainda valem)
        cx = {k: velho[k] for k in cx if velho.get(k)} | {k: v for k, v in cx.items() if not velho.get(k)}
        print(L, 'sem os textos das masmorras; mantendo os nomes traduzidos anteriores')
    for a in do_mundo:
        if a in EN and a not in cx and a not in de_masmorra: cx[a] = []
    for a in de_masmorra:   # masmorra sem nome: a versão nova (_x2) herda a masmorra da antiga
        if a in EN and a not in cx:
            b = porArq.get(re.sub(r'_x2$', '', arq.get(a, '')))
            cx[a] = cx[b] if b and b != a and isinstance(cx.get(b), list) and cx[b] else 'm'
    for a in jornada:
        if a in EN and a not in cx: cx[a] = 'j'
    d['cx'] = dict(sorted(cx.items(), key=lambda x: int(x[0])))
    if L == 'enUS': cx_en = d['cx']
    json.dump(d, open(f, 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':'))
    ex = d['cx'].get('578875')
    print(L, sum(1 for v in cx.values() if isinstance(v, list) and v), 'aspectos com masmorra ·', sum(1 for v in cx.values() if v == []), 'só no mundo ·', sum(1 for v in cx.values() if v == 'j'), 'jornada ·', sum(1 for v in cx.values() if v == 'm'), 'masmorra sem nome', '(nomes em inglês: %d)' % sem if sem else '', '· ex.:', ex)
