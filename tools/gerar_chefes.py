"""Gera data/chefes.json: tabela de drops dos chefes da Temporada 16 (Tyrael's Gambit, patch 3.3.1).

Fontes conferidas em 30/11/2026, 08/12/2026 e 15/12/2026:
  - op.gg/diablo4/boss-loot-tables (lista principal, por classe; em 15/12 não foi possível abrir, vale a conferência de 08/12)
  - d4guides.gg/en/loot-table (Temporada 16, sem classe; em 15/12 não mostrava as listas de Astaroth e Bartuc)
  - aoeah.com (Season 16 boss loot table, 04/12/2026) para conferir; onde divergem, o item fica nos dois chefes com aviso
  - d4guides.gg (Reaper bosses) / timesaver.gg / notas do patch 3.3.0 para chaves, níveis e como farmar
Os nomes dos itens são casados com os nomes oficiais em data/enUS.json (Diablo4Companion).

Uso: python3 tools/gerar_chefes.py
"""
import json, os, re
REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
EN = json.load(open(os.path.join(REPO, 'data', 'enUS.json'), encoding='utf-8'))['u']
norm = lambda s: re.sub(r"[^a-z0-9]", '', s.lower().replace('’', "'"))
BYNAME = {}
for k, v in EN.items():
    for kk in k.split(';'):
        if kk.startswith('Talisman_'): continue
        BYNAME.setdefault(norm(v[0]), [])
        if kk not in BYNAME[norm(v[0])]: BYNAME[norm(v[0])].append(kk)
# o código "base" primeiro (sem prefixo de temporada), para o nome
for n in BYNAME: BYNAME[n].sort(key=lambda x: (x.startswith('S') and x[1:3].isdigit(), x))

CHAVES = {
    'covil': {'pt': 'Chave de Covil', 'en': 'Lair Key',
              'como': 'Pelo texto do jogo: Espólios de Chaves dos Planos de Guerra, Dádivas Torturadas na Maré Infernal, Chefes Mundiais e eventos de Legião, Tesouros da Árvore dos Sussurros e Cidade Subterrânea de Kurast (só no Suplício). A rota mais rápida é a Maré Infernal com o nó Retorcer e Definhar (Writhe and Rot): Chaves de Covil saem dos Reflexos de Duriel.',
              'uso': 'Abre o baú (Hoard) dos chefes Iniciantes depois da luta. A luta em si é livre.'},
    'maior': {'pt': 'Chave de Covil Maior', 'en': 'Greater Lair Key',
              'como': 'Cai dos baús dos chefes Iniciantes (Varshan, Grigoire, Fera no Gelo, Lorde Zir, Urivar). Ou seja: farme os Iniciantes com Chaves de Covil e junte as Maiores.',
              'uso': 'Abre o baú dos chefes Maiores (Duriel, Andariel, Arauto do Ódio, Carniceiro).'},
    'superior': {'pt': 'Chave de Covil Superior', 'en': 'Superior Lair Key',
                 'como': 'Depois de matar um chefe de covil, às vezes aparece uma emboscada de Belial. Derrotar essa emboscada deixa cair a Chave Superior (e mais uma rodada de loot do chefe); o tesouro dele cai só para quem abriu aquele baú. Só cai no Suplício. A aoeah cita também as Deathtoll Chambers como fonte. Antes da Temporada 14 era a Casca do Traidor (Betrayer\'s Husk); alguns guias ainda falam em 2 Cascas.',
                 'uso': 'Abre o Tesouro de Belial e o baú do Conselho dos Ceifadores (Colheita do Ceifador), 1 chave por jogador.'},
    'escalada': {'pt': 'Sigilo de Escalada', 'en': 'Escalation Sigil',
                 'como': 'Junte 5 Sigilos de Masmorra do Pesadelo e transmute no Cubo Horádrico: saem 1 Sigilo de Escalada (os Sigilos de Pesadelo saem das masmorras ou são feitos no Ocultista com Pó de Sigilo). Nos Planos de Guerra (Geral), o nó Masmorras de Recrudescimento (Escalation Dungeons) faz as atividades de Masmorra do Pesadelo virarem Masmorras em Escalada com mais frequência. Use o Sigilo e siga as masmorras em sequência até o Covil de Astaroth.',
                 'uso': 'Entrada da Masmorra do Pesadelo em Escalada. Nos Planos de Guerra, Pesadelos Recorrentes (Recurring Nightmare) faz os chefes das masmorras soltarem Sigilos de Escalada.'},
    'hordas': {'pt': 'Bússola das Hordas Infernais', 'en': 'Infernal Hordes Compass',
               'como': 'Entre nas Hordas Infernais com a Bússola e junte 666 Éter Ardente (Burning Aether) na mesma corrida para enfrentar Bartuc.',
               'uso': 'Entrada das Hordas Infernais.'},
    'tristram': {'pt': 'Entrada em Uber Tristram', 'en': 'Uber Tristram entrance',
                 'como': 'Desde a Temporada 16, Diablo, Mefisto e Baal são Chefes de Covil, com entrada em Uber Tristram. A luta é livre; cada jogador precisa de 1 Moeda da Sorte de Wirt (Wirt\'s Lucky Coin) para abrir o próprio baú. A fonte de Tristram não é mais a entrada (desativada no patch 3.3.1). Os Pesadelos Despertos (Waking Nightmares) continuam e abrem com Chave de Masmorra Pesadelo.',
                 'uso': 'Acesso aos Males Supremos como Chefes de Covil.'},
}

# (id, nome pt, nome en, nível, local, chave do baú, troféu, {classe: [itens]})
B = [
 ('varshan', 'Eco de Varshan', 'Echo of Varshan', 'Iniciante', 'Toca Maligna · Árvore dos Sussurros (Malignant Burrow)', 'covil', 'Malignant Heart', {
   'Barbarian': ['100,000 Steps', 'Overkill', 'Shard of Verathiel'], 'Druid': ['Autumnal Crown', 'Greatstaff of the Crone', 'Shard of Verathiel', 'Stone of Vehemen'],
   'Necromancer': ['Black River', "Hangman's Hand", 'Shard of Verathiel', 'The Hand of Naz'], 'Paladin': ['Seal of the Second Trumpet', 'Shard of Verathiel', 'Wreath of Auric Laurel'],
   'Rogue': ["Death's Pavane", 'Eaglehorn', "Pitfighter's Gull", 'Shard of Verathiel'], 'Sorcerer': ['Levin Grasp', 'Onyx Soul', 'Raiment of the Sea', 'Shard of Verathiel'],
   'Spiritborn': ["Balazan's Maxtlatl", 'Wound Drinker'], 'Warlock': ["Ae'grom's Schism", 'Seal of the Ophanim', 'Shard of Verathiel', 'Thrice-Woven Nightmare']}),
 ('grigoire', 'Grigoire, o Santo Galvânico', 'Grigoire, The Galvanic Saint', 'Iniciante', 'Salão do Penitente · Estepes Secas (Hall of the Penitent)', 'covil', 'Living Steel', {
   'Barbarian': ["Gohr's Devastating Grips", "Might of Qual-Kehk", "Paingorger's Gauntlets"], 'Druid': ["Hunter's Zenith", "Paingorger's Gauntlets", 'The Basilisk', 'Will of Stone'],
   'Necromancer': ['Deathgrip', "Paingorger's Gauntlets", 'The Mortacrux'], 'Paladin': ['Bastion of Sir Matthias', "Paingorger's Gauntlets", 'Sunbrand'],
   'Rogue': ['Desperate March', "Paingorger's Gauntlets", 'The Maestro'], 'Sorcerer': ["Paingorger's Gauntlets", 'Strike of Stormhorn', 'The Oculus', 'Vision of the Firestorm'],
   'Spiritborn': ["Paingorger's Gauntlets", "Peacemonger's Signet", 'Sunstained War-Crozier'], 'Warlock': ['Cage of Madness', 'Hands of the Worldbreaker', "Paingorger's Gauntlets", 'Seed of Horazon', 'Sire of Sin']}),
 ('fera', 'A Fera no Gelo', 'The Beast in the Ice', 'Iniciante', 'Fenda Glacial · Picos Partidos (Glacial Fissure)', 'covil', 'Distilled Fear', {
   'Barbarian': ['Ring of the Ravenous', 'The Relentless Heart'], 'Druid': ['Accord of the Wilds', "Airidah's Inexorable Will", 'Malefic Crescent'],
   'Necromancer': ['Deathless Visage', 'Howl from Below', 'Signet of Pelghain'], 'Paladin': ["Light's Rebuke", 'Sanctis of Kethamar'],
   'Rogue': ['Orphan Maker', "Saboteur's Signet", 'Signet of Pelghain'], 'Sorcerer': ['Gift of Frost', 'Signet of Pelghain', 'Starfall Coronet', 'Vox Omnium'],
   'Spiritborn': ['Protection of the Prime', 'Scorn of the Earth'], 'Warlock': ["Hellhound's Sabatons", "Kabraxis' Will", 'The Eightfold Idol']}),
 ('zir', 'Lorde Zir', 'Lord Zir', 'Iniciante', 'O Caminho Escurecido · Picos Partidos (The Darkened Way)', 'covil', 'Exquisite Blood', {
   'Barbarian': ['Fields of Crimson', 'Twin Strikes', "X'Fal's Corroded Signet"], 'Druid': ["Gathlen's Birthright", "Unsung Ascetic's Wraps", 'Waxing Gibbous', "X'Fal's Corroded Signet"],
   'Necromancer': ["Cruor's Embrace", "Deathspeaker's Pendant", 'Sanguivor, Blade of Zir', "X'Fal's Corroded Signet"], 'Paladin': ['Judgment of Auriel', "Judicant's Glaivehelm"],
   'Rogue': ['Shroud of Khanduras', 'Skyhunter', 'The Umbracrux', "X'Fal's Corroded Signet"], 'Sorcerer': ['Fang of the Vipermagi', 'Rimeblood', 'Staff of Lam Esen', "X'Fal's Corroded Signet"],
   'Spiritborn': ['Ring of the Midday Hunt', 'Ring of Writhing Moon', "X'Fal's Corroded Signet"], 'Warlock': ['Dirge of Odium', 'Elegy', 'Fleshwrit Carapace', "X'Fal's Corroded Signet"]}),
 ('urivar', 'Urivar', 'Urivar', 'Iniciante', 'Campos do Julgamento · Nahantu (Fields of Judgement)', 'covil', "Judicator's Mask", {
   'Barbarian': ["Mantle of Mountain's Fury", 'Unbroken Chain', "Yen's Blessing"], 'Druid': ['Dark Howl', 'Dolmen Stone', 'Kilt of Blackwing', "Yen's Blessing"],
   'Necromancer': ["Blood Artisan's Cuirass", 'Gospel of the Devotee', 'Will of Rathma', "Yen's Blessing"], 'Paladin': ["Cathedral's Song", "Herald's Morningstar", "Yen's Blessing"],
   'Rogue': ["Cassia's Grace", 'Windforce', 'Writhing Band of Trickery', "Yen's Blessing"], 'Sorcerer': ['Flamescar', 'Iceheart Brais', 'Molten Band', "Yen's Blessing"],
   'Spiritborn': ['Band of First Breath', "Sunbird's Gorget", "Yen's Blessing"], 'Warlock': ['Cowl of Malefic Torment', 'Infernal Homunculus', 'The Blade of Sight Aflame', "Yen's Blessing"]}),
 ('duriel', 'Eco de Duriel', 'Echo of Duriel', 'Maior', 'Fenda Escancarada · Kehjistan (Gaping Crevasse)', 'maior', 'Shard of Agony', {
   'Barbarian': ["Dark Stalker's Medallion", 'Rage of Harrogath', 'Razorplate', 'Sabre of Tsasgal'], 'Druid': ['Fractured Runestone', "Greenwalker's Oath", 'Mark of the Old Wolf', 'Razorplate'],
   'Necromancer': ['Mutilator Plate', "Path of Trag'Oul", 'Razorplate', 'The Undercrown'], 'Paladin': ['Razorplate', 'Supplication', 'Ward of the White Dove'],
   'Rogue': ['Bands of Ichorous Rose', 'Condemnation', 'Razorplate', "Sea Lord's Fine Gloves"], 'Sorcerer': ['Blue Rose', 'Galvanic Azurite', 'Razorplate', 'Staff of Endless Rage'],
   'Spiritborn': ['Razorplate', "Widow's Web", 'Wushe Nak Pa'], 'Warlock': ['Gauntlets of Sheol', 'Morlu Fleshward', 'Razorplate', 'Rictus of Terror', 'Scourge of Duriel']}),
 ('andariel', 'Eco de Andariel', 'Echo of Andariel', 'Maior', 'Salão do Enforcado · Kehjistan (Hanged Man\'s Hall)', 'maior', 'Pincushioned Doll', {
   'Barbarian': ["Ancients' Oath", 'Emblem of Staalbreak', 'Godslayer Crown', 'Hellhammer'], 'Druid': ['Godslayer Crown', "Greenwalker's Signet", 'Insatiable Fury', "Storm's Companion"],
   'Necromancer': ['Ebonpiercer', 'Godslayer Crown', "Kessime's Legacy", 'Lidless Wall'], 'Paladin': ['Argent Veil', 'Dawnfire', 'Godslayer Crown'],
   'Rogue': ["Assassin's Stride", 'Beastfall Boots', 'Deathmask of Nirmitruq', 'Godslayer Crown'], 'Sorcerer': ["Drognan's Anguish", "Esadora's Overflowing Cameo", 'Godslayer Crown', 'Orsivane'],
   'Spiritborn': ['Craze of the Dead God', 'Godslayer Crown', 'Jacinth Shell'], 'Warlock': ['Anathema of the Primes', 'Godslayer Crown', 'Night Terror', 'Scepter of the Three']}),
 ('arauto', 'Arauto do Ódio', 'Harbinger of Hatred', 'Maior', 'Covil do Arauto · Nahantu (Harbinger\'s Den)', 'maior', 'Abhorrent Heart', {
   'Barbarian': ['Bane of Ahjad-Den', "Nomad's Longing Heart", 'Temerity', 'Ugly Bastard Helm'], 'Druid': ['Fleshrender', "Ifeh's Dire Totem", 'Might of the Ursine', 'Temerity', 'Tempest Roar'],
   'Necromancer': ['Blood Wake', 'Greaves of the Empty Tomb', "Indira's Memory", 'Pact of Bone', 'Temerity', 'The Gloom Ward'], 'Paladin': ['Gate of the Red Dawn', 'Mantle of the Grey', 'Temerity'],
   'Rogue': ["Etna's Lost Dagger", "Scoundrel's Leathers", 'Shrouded Gift', 'Temerity'], 'Sorcerer': ['Flameweaver', 'Gloves of the Illuminator', 'Sidhe Bindings', "Tal Rasha's Iridescent Loop", 'Temerity'],
   'Spiritborn': ['Protean Heart', 'Sepazontec', 'Temerity'], 'Warlock': ["Bridle of Tor'Baalos", 'Spine of Tathamet', 'Temerity', 'The Fecund Seal']}),
 ('carniceiro', 'O Carniceiro', 'The Butcher', 'Maior', 'O Assador · Gea Kul (The Broiler)', 'maior', 'Fresh Meat', {
   'Barbarian': ['Chainscourged Mail', "Ramaladni's Magnum Opus", 'Ring of Red Furor', "The Butcher's Cleaver"], 'Druid': ['Fury of the Wilds', 'Heart of Azgar', 'Purified Lightbringer', "The Butcher's Cleaver"],
   'Necromancer': ['Mace of King Leoric', 'Red Blessing', "The Butcher's Cleaver", 'Vengeful Sinew'], 'Paladin': ['March of the Stalwart Soul', 'Red Sermon', "The Butcher's Cleaver"],
   'Rogue': ['Cowl of the Nameless', 'Fist of the Iron Rose', "Scoundrel's Kiss"], 'Sorcerer': ['Emberfury', "Shanar's Resonance", 'Staff of Zerae'],
   'Spiritborn': ['Hesha e Kesungi', 'Path of the Emissary'], 'Warlock': ['Hellbrand Signet', 'Lurid Pact', "Moloch's Beating Flame", 'Nails of the Gore-Crowned', "The Butcher's Cleaver"]}),
 ('astaroth', 'Astaroth', 'Astaroth', 'Pesadelo', 'Masmorra do Pesadelo em Escalada (Escalating Nightmare Dungeon)', 'escalada', 'Ash of the Charred Duke', {
   'Barbarian': ['Battle Trance', 'Crown of Lucion', 'Hooves of the Mountain God', 'The Third Blade'], 'Druid': ['Crown of Lucion', 'Dirge of Airidah', "Mad Wolf's Glee", 'Wildheart Hunger'],
   'Necromancer': ['Blood Moon Breeches', 'Bloodless Scream', 'Crown of Lucion', 'Ring of the Sacrilegious Soul'], 'Paladin': ['Crown of Lucion', "Griswold's Opus", 'Herald of Zakarum'],
   'Rogue': ["Asheara's Khanjar", 'Crown of Lucion', 'Eyes in the Dark', "Gladiator's Triumph"], 'Sorcerer': ['Crown of Lucion', "Esu's Heirloom", 'Fractured Winterglass', 'Hail of Verglas'],
   'Spiritborn': ['Crown of Lucion', 'Echo of Kwatli', 'Ring of the Midnight Sun', 'Rod of Kepeleke'], 'Warlock': ['Bindings of Attrition', 'Crown of Lucion', 'Footfalls of the Waning World', 'Hecaton Chasm', 'Litany of Sable']}),
 ('bartuc', 'Bartuc', 'Bartuc, Lord of Chaos', 'Hordas', 'Hordas Infernais (Infernal Hordes)', 'hordas', 'Chaotic Essence', {
   'Barbarian': ["Arreat's Bearing", 'Azurewrath', 'The Open Eye of Gorgorra', 'Tuskhelm of Joritz the Mighty'], 'Druid': ['Azurewrath', 'Earthbreaker', 'Khamsin Steppewalkers', 'Mjölnic Ryng'],
   'Necromancer': ['Azurewrath', "Gravewalker's Hand", 'Omen of Pain', 'The Unmaker'], 'Paladin': ['Arcadia', 'Azurewrath', 'Sundered Night'],
   'Rogue': ['Azurewrath', 'Grasp of Shadow', 'Misericorde', 'Word of Hakan'], 'Sorcerer': ['Axial Conduit', 'Azurewrath', 'Ophidian Iris', 'Raiment of the Infinite'],
   'Spiritborn': ['Harmony of Ebewaka', "Loyalty's Mantle"], 'Warlock': ['Azurewrath', 'Eye of Baal', 'Hand of Apotheosis', 'Sashes of the Wretched', 'The Hemat Stone']}),
 ('supremos', 'Baal · Mefisto · Diablo', 'Prime Evils', 'Covil', 'Uber Tristram (entrada dos Chefes de Covil) · também nos Pesadelos Despertos', 'tristram', '', {
   '*': ["Arioc's Needle", "Henri's Perquisition", 'In-Geom', "Messerschmidt's Reaver", 'The Furnace', "Leoric's Crown", 'Nemesis Bracers', "Squirt's Blouse", 'Stone of Jordan']}),
]
# Temporada 16: Conselho dos Ceifadores (Ceifador Corrompido + Ceifador Fraturado), só no reino sazonal.
# Ainda não há lista própria de únicos publicada (op.gg: "still being verified"); as fontes citam os míticos.
# Temporada 16: nós dos Planos de Guerra que garantem os únicos de um chefe (notas do patch 3.3.0)
PLANOS = {
    'grigoire': "Gambito de Grigoire (Grigoire's Gambit): os Cavaleiros de Grigoire na Maré Infernal sempre soltam únicos do Grigoire.",
    'duriel': "Invasão de Duriel (Duriel's Invasion): Duriel na Maré Infernal sempre solta únicos do Duriel.",
    'zir': "Filhos de Zir (Children of Zir): os Busca-sangues no Fosso sempre soltam únicos do Lorde Zir.",
    'andariel': "Chamas de Angústia (Embers of Anguish): matar Andariel no Fosso sempre solta únicos da Andariel.",
    'fera': "Longe do Frio (Out of the Cold): a Fera no Gelo pode emboscar no chefe da Masmorra do Pesadelo e sempre solta os itens dela.",
    'astaroth': "Cão de Astaroth (Dog of Astaroth): o Amálgama de Fúria nas Masmorras do Pesadelo sempre solta únicos de Astaroth.",
}
# onde as duas fontes discordam (op.gg x aoeah Temporada 16): o item também pode estar neste outro chefe
DIVERGE = {"The Relentless Heart": 'urivar', 'Vengeful Sinew': 'urivar',
           'Ring of Red Furor': 'grigoire', "Cruor's Embrace": 'grigoire', 'Bands of Ichorous Rose': 'grigoire', "Saboteur's Signet": 'grigoire',
           'The Undercrown': 'fera', "Assassin's Stride": 'fera', "Scoundrel's Kiss": 'fera',
           'Emblem of Staalbreak': 'varshan', 'Waxing Gibbous': 'varshan',
           "Nomad's Longing Heart": 'zir', 'Red Blessing': 'zir', 'Staff of Zerae': 'zir',
           'Hooves of the Mountain God': 'duriel', "Gathlen's Birthright": 'duriel', 'Rod of Kepeleke': 'duriel',
           'Will of Stone': 'arauto',
           'Eyes in the Dark': 'arauto', 'Levin Grasp': 'arauto', 'Rimeblood': 'arauto', 'Jacinth Shell': 'arauto',
           'Will of Rathma': 'andariel', 'Elegy': 'andariel'}

GERAL = ['Azurewrath', 'Rustbitten Dirk', 'Shard of Verathiel', "The Butcher's Cleaver", 'Thousand-Eye Reaver', 'Crown of Lucion', 'Endurant Faith', 'Fists of Fate', 'Flickerstep',
         'Frostburn', 'Godslayer Crown', "Paingorger's Gauntlets", 'Penitent Greaves', "Rakanoth's Wake", 'Razorplate', 'Soulbrand', 'Tassets of the Dawning Sky', 'Temerity', "Tibault's Will",
         'Wyrdskin', "Yen's Blessing", "Banished Lord's Talisman", 'Blood-Mad Idol', "Locran's Talisman", "Mother's Embrace", 'Signet of Pelghain', "Thundergod's Blessing", 'Wendigo Brand', "X'Fal's Corroded Signet"]
MITICOS = ['Ahavarion, Spear of Lycander', 'Doombringer', "El'Druin, Sword of Justice", 'Nesekem, the Herald', 'Shattered Vow', 'The Grandfather', "Andariel's Visage", 'Harlequin Crest',
           'Heir of Perdition', 'Shroud of False Death', "Tyrael's Might", 'Melted Heart of Selig', 'Ring of Starless Skies']
B.append(('ceifadores', 'Conselho dos Ceifadores', 'Reaper Council (Corrupted + Fractured Reaper)', 'Temporada',
          'Limiar do Pandemônio (Pandemonium Threshold) · entradas perto de Cerrigar (Scosglen) e em Serac Rapture (Picos Partidos); alguns guias ainda citam Zarbinzet (Hawezar), o local anunciado antes · só no reino sazonal; libera depois da missão da temporada', 'superior', '',
          {'*': MITICOS}))

faltou = set()
def ids(names):
    out = []
    for n in names:
        k = BYNAME.get(norm(n))
        if k: out.append(';'.join(k))
        else: faltou.add(n); out.append('?' + n)
    return out

chefes = []
for bid, pt, en, nivel, local, chave, trofeu, itens in B:
    c = {'id': bid, 'pt': pt, 'en': en, 'nivel': nivel, 'local': local, 'chave': chave, 'trofeu': trofeu,
         'itens': {c: ids(v) for c, v in itens.items()}}
    if bid in PLANOS: c['planos'] = PLANOS[bid]
    chefes.append(c)
dv = {}
for n, outro in DIVERGE.items():
    for k in BYNAME.get(norm(n), []): dv[k] = outro
out = {'temporada': 16, 'nome': "Tyrael's Gambit", 'atualizado': '2026-12-23', 'patch': '3.3.1',
       'regras': ['Chefes de covil abrem a partir do Suplício I. A luta é livre; a chave abre o baú (Hoard) depois.',
                  'Belial deixa escolher a lista de outro chefe e tem chance bem maior de item mítico.',
                  'O troféu de cada chefe pode ser transmutado no Cubo Horádrico em itens do baú daquele chefe.',
                  'Planos de Guerra (Temporada 16): o nó Arsenal Exótico (Exotic Armory) faz os baús (Hoard) darem 1 único genérico garantido a mais.',
                  'Conselho dos Ceifadores (Temporada 16): ainda sem lista própria de únicos publicada; as fontes falam em chance alta de mítico.'],
       'chaves': CHAVES, 'chefes': chefes, 'divergem': dv,
       'belial': {'id': 'belial', 'pt': 'Belial, Senhor das Mentiras', 'en': 'Belial, Lord of Lies', 'nivel': 'Exaltado', 'local': 'Palácio do Enganador · Kehjistan (oeste do ponto de Tarsarak)', 'chave': 'superior',
                  'planos': 'Enganação Infernal (Infernal Deception, árvore Chefes de Covil): Belial pode emboscar depois das Hordas Infernais; a chance aumenta a cada onda concluída.'},
       'geral': ids(GERAL), 'miticos': ids(MITICOS),
       'fontes': ['notas dos patches 3.3.0 e 3.3.1 (news.blizzard.com)', 'op.gg/diablo4/boss-loot-tables (conferido em 08/12)', 'aoeah.com (Season 16 boss loot table)', 'd4guides.gg', 'd4-forge.com', 'timesaver.gg']}
json.dump(out, open(os.path.join(REPO, 'data', 'chefes.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
print('chefes:', len(chefes), '· itens sem nome oficial:', sorted(faltou))
