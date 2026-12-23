"""Gera a chave "filtro" de data/arvores.json: os números (SNO) que o código do filtro de saque do jogo usa.

O código do filtro (Opções > Jogabilidade > Filtro de Saque > Importar) é protobuf em base64. As condições
"É um Único específico", "Bônus de conjunto de talismã" e "Tipo de item" guardam o número SNO do item,
do conjunto ou do tipo. Este script tira esses números do CoreTOC do projeto d4data (DiabloTools, MIT):
grupo 73 = itens, 98 = tipos de item, 109 = conjuntos de talismã.

Uso: python3 tools/gerar_filtro.py <caminho do CoreTOC.dat.json>
"""
import json, os, re, sys
REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
toc = json.load(open(sys.argv[1], encoding='utf-8'))
inv = lambda g: {v: int(k) for k, v in toc[g].items()}
ITEM, TIPO, SET = inv('73'), inv('98'), inv('109')
EN = json.load(open(os.path.join(REPO, 'data', 'enUS.json'), encoding='utf-8'))['u']
itens = {}
for chave in EN:
    for k in chave.split(';'):
        if k in ITEM: itens[k] = ITEM[k]
conj = {k: v for k, v in SET.items() if k.startswith('Talisman_')}
TIPOS = ['Helm', 'ChestArmor', 'Gloves', 'Legs', 'Boots', 'Amulet', 'Ring', 'Shield', 'Focus', 'OffHandTotem', 'HoradricSeal', 'Charm',
         'Axe', 'Axe2H', 'Mace', 'Mace2H', 'Sword', 'Sword2H', 'Dagger', 'Wand', 'Staff', 'Bow', 'Crossbow2H', 'Polearm', 'Scythe', 'Scythe2H',
         'Flail', 'Glaive', 'Quarterstaff']
tipos = {t: TIPO[t] for t in TIPOS if t in TIPO}
out_path = os.path.join(REPO, 'data', 'arvores.json')
A = json.load(open(out_path, encoding='utf-8'))
A['filtro'] = {'i': itens, 'c': conj, 't': tipos}
json.dump(A, open(out_path, 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':'))
faltam = [t for t in TIPOS if t not in TIPO]
print('filtro:', len(itens), 'itens ·', len(conj), 'conjuntos ·', len(tipos), 'tipos', ('· tipos não achados: ' + ', '.join(faltam)) if faltam else '')
