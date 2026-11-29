"""Roteiro visual de "Por que Jesus nunca cobrou o dízimo": um vídeo/foto do Pixabay por trecho da narração.

Cada cena: (início em segundos, chave da mídia, cartão ou None, movimento)
O fim de cada cena é o início da próxima. Cenas seguidas com a mesma chave viram uma tomada só.
Movimentos (fotos e vídeos): 'in' (aproxima), 'out' (afasta), 'esq'/'dir', 'cima'/'baixo'.
Cartão: nome de um PNG em cartoes/; 'nome@3.5' mostra o cartão só nos primeiros 3,5 s; 'a@4|b' em sequência.

MIDIA: chave -> (tipo, busca no Pixabay em inglês, qual resultado usar: 0 = o primeiro que serve)
  tipo 'video' -> midia/<chave>.mp4   ·   tipo 'foto' -> midia/<chave>.jpg
  Para trocar um clipe: apague a linha dele em midia/indice.json e rode baixar_pixabay.py de novo,
  ou fixe o id em ESCOLHA.
"""

MIDIA = {
    # abertura
    'biblia_vela': ('video', 'bible candle', 0),
    'biblia_paginas': ('video', 'bible pages turning', 0),
    'lendo_biblia': ('video', 'reading bible', 0),
    'pergaminho': ('video', 'ancient scroll', 0),
    'deserto_andando': ('video', 'man walking desert', 0),
    'vela': ('video', 'candle flame dark', 0),
    'biblia_luz': ('video', 'holy bible light', 0),
    'ceu_noite': ('video', 'starry night sky timelapse', 0),
    # Abraão e Jacó
    'caravana': ('video', 'camel caravan desert', 0),
    'ruinas_por_do_sol': ('video', 'ancient ruins sunset', 0),
    'colheita_maos': ('video', 'hands wheat harvest', 0),
    'deserto_dunas': ('video', 'desert dunes', 0),
    'maos_luz': ('video', 'open hands light', 0),
    'nascer_sol_deserto': ('video', 'sunrise desert', 0),
    # a lei e o dízimo da terra
    'cidade_antiga': ('video', 'ancient city old town', 0),
    'trigo': ('video', 'wheat field wind', 0),
    'vinho': ('video', 'pouring red wine', 0),
    'azeite': ('video', 'olive oil pouring', 0),
    'frutas': ('video', 'figs grapes fruit', 0),
    'gado': ('video', 'cattle pasture', 0),
    'ovelhas': ('video', 'flock of sheep', 0),
    'agricultor': ('video', 'farmer harvest field', 0),
    'dinheiro_conta': ('video', 'counting money', 0),
    # Levitas e proteção social
    'livro_antigo': ('video', 'old book pages', 0),
    'colinas': ('video', 'hills landscape aerial', 0),
    'templo_ruinas': ('video', 'temple ruins columns', 0),
    'incenso': ('video', 'incense smoke', 0),
    'lamparina': ('video', 'oil lamp flame', 0),
    'vila_antiga': ('video', 'old stone village', 0),
    'idosa': ('video', 'old woman portrait', 0),
    'crianca': ('video', 'child sad', 0),
    'viajante': ('video', 'traveler walking road', 0),
    'pao_partir': ('video', 'breaking bread', 0),
    'maos_ajuda': ('video', 'helping hand', 0),
    # Malaquias
    'celeiro_vazio': ('video', 'empty old barn', 0),
    'arando': ('video', 'plowing field', 0),
    'graos': ('video', 'grain sack', 0),
    'jarros': ('video', 'clay pots pottery', 0),
    'nuvens_chuva': ('video', 'rain clouds', 0),
    'chuva_campo': ('video', 'rain field', 0),
    'moedas_ouro': ('video', 'gold coins', 0),
    'multidao': ('video', 'crowd people walking', 0),
    # Jesus e a tribo de Judá
    'galileia': ('video', 'sea of galilee', 0),
    'jerusalem': ('video', 'jerusalem', 0),
    'leao': ('video', 'lion', 0),
    'barco_pesca': ('video', 'fishing boat sea', 0),
    'caminho': ('video', 'path walking nature', 0),
    'mulheres': ('video', 'women walking together', 0),
    'repartir': ('video', 'sharing food table', 0),
    'bolsa': ('video', 'leather pouch coins', 0),
    'maos_dando': ('video', 'hands giving', 0),
    # o imposto do templo
    'moedas_antigas': ('video', 'old coins', 0),
    'moedas_prata': ('video', 'silver coins', 0),
    'peixe': ('video', 'fish water', 0),
    # os fariseus
    'horta': ('video', 'herb garden', 0),
    'hortela': ('video', 'mint leaves', 0),
    'cominho': ('video', 'cumin spices', 0),
    'raios_luz': ('video', 'sun rays forest', 0),
    'orando': ('video', 'man praying', 0),
    'pobre': ('video', 'homeless man', 0),
    'orando_so': ('video', 'praying alone silhouette', 0),
    'ouro': ('video', 'gold shine', 0),
    # a igreja
    'nascer_sol': ('video', 'sunrise clouds', 0),
    'cruz': ('video', 'cross sunset', 0),
    'familia_mesa': ('video', 'family dinner table', 0),
    'colheita': ('video', 'wheat harvest', 1),
    # encerramento
    'maos_moedas': ('video', 'hands coins', 0),
    'oracao_maos': ('video', 'praying hands', 0),
    'idoso': ('video', 'elderly man sad', 0),
    'negocio': ('video', 'business handshake money', 0),
    'campo_por_do_sol': ('video', 'field sunset', 0),
    'coracao_maos': ('video', 'hands heart', 0),
}

# fotos só para a thumbnail (não entram no vídeo)
MIDIA.update({
    'thumb_moedas': ('foto', 'ancient coins hand', 0),
    'thumb_oferta': ('foto', 'hands offering coins', 0),
    'thumb_biblia': ('foto', 'bible candle dark', 0),
})
EXTRAS = ['thumb_moedas', 'thumb_oferta', 'thumb_biblia']

# id do Pixabay fixado à mão para alguma chave (quando o primeiro resultado não serve)
ESCOLHA = {}

CENAS = [
    # Abertura: o silêncio dos evangelhos
    (0.00, 'biblia_vela', None, 'in'),
    (5.82, 'biblia_paginas', 'evangelhos', 'in'),
    (10.52, 'lendo_biblia', None, 'in'),
    (16.06, 'pergaminho', None, 'esq'),
    (19.42, 'deserto_andando', None, 'in'),
    (25.40, 'vela', None, 'in'),
    (27.88, 'biblia_luz', None, 'out'),
    (33.16, 'ceu_noite', 'abertura', 'in'),
    # Gênesis 14: Abraão e Melquisedeque
    (38.54, 'pergaminho', 'cap1@4', 'in'),
    (44.04, 'caravana', None, 'dir'),
    (48.22, 'ruinas_por_do_sol', None, 'in'),
    (53.32, 'colheita_maos', 'v_gn14_20', 'in'),
    (58.14, 'deserto_dunas', None, 'esq'),
    (61.30, 'maos_luz', None, 'in'),
    (65.44, 'ceu_noite', None, 'out'),
    (69.02, 'nascer_sol_deserto', 'v_gn28_22', 'in'),
    (72.90, 'vela', None, 'out'),
    # A lei: o dízimo da terra
    (77.74, 'caravana', 'cap2@4', 'in'),
    (81.16, 'cidade_antiga', None, 'dir'),
    (84.24, 'livro_antigo', None, 'in'),
    (89.10, 'lamparina', None, 'in'),
    (93.14, 'trigo', 'nao_dinheiro', 'in'),
    (96.42, 'trigo', None, 'in'),
    (96.94, 'vinho', None, 'in'),
    (97.52, 'azeite', None, 'in'),
    (98.94, 'frutas', None, 'in'),
    (100.12, 'gado', None, 'dir'),
    (100.72, 'ovelhas', None, 'esq'),
    (101.92, 'agricultor', None, 'in'),
    (106.40, 'dinheiro_conta', None, 'out'),
    # Números 18: a herança dos levitas
    (109.88, 'livro_antigo', 'cap3@4', 'out'),
    (111.96, 'pergaminho', 'v_nm18_21', 'in'),
    (121.06, 'colinas', None, 'dir'),
    (125.12, 'templo_ruinas', None, 'in'),
    (127.60, 'incenso', None, 'in'),
    (132.30, 'lamparina', None, 'out'),
    (136.42, 'vila_antiga', 'v_dt14_28', 'in'),
    (144.82, 'viajante', None, 'dir'),
    (145.76, 'viajante', None, 'dir'),
    (147.00, 'crianca', None, 'in'),
    (147.70, 'idosa', None, 'in'),
    (148.92, 'pao_partir', None, 'in'),
    (153.58, 'maos_ajuda', None, 'in'),
    # Malaquias 3
    (156.28, 'pergaminho', 'cap4@4|v_ml3_10', 'in'),
    (166.18, 'celeiro_vazio', None, 'in'),
    (170.48, 'arando', None, 'dir'),
    (174.12, 'idosa', None, 'out'),
    (177.92, 'graos', None, 'in'),
    (183.18, 'jarros', None, 'esq'),
    (185.20, 'azeite', None, 'in'),
    (185.86, 'vinho', None, 'in'),
    (186.64, 'nuvens_chuva', None, 'in'),
    (190.80, 'chuva_campo', None, 'in'),
    (193.30, 'moedas_ouro', None, 'out'),
    (198.10, 'multidao', None, 'in'),
    # Jesus: a tribo errada
    (203.04, 'galileia', 'cap5@4', 'in'),
    (208.54, 'incenso', None, 'in'),
    (213.84, 'templo_ruinas', None, 'out'),
    (217.36, 'leao', 'juda', 'in'),
    (221.20, 'galileia', None, 'dir'),
    (225.00, 'barco_pesca', None, 'in'),
    (228.08, 'pergaminho', None, 'in'),
    (232.26, 'livro_antigo', 'v_hb7_14', 'in'),
    (238.14, 'caminho', None, 'in'),
    (242.82, 'mulheres', 'v_lc8_3', 'in'),
    (252.92, 'bolsa', None, 'in'),
    (259.46, 'maos_dando', None, 'in'),
    # O imposto do templo não era dízimo
    (263.82, 'moedas_antigas', 'cap6@4', 'in'),
    (267.52, 'moedas_prata', None, 'in'),
    (273.20, 'jerusalem', None, 'dir'),
    (279.38, 'peixe', None, 'in'),
    (285.62, 'moedas_antigas', 'tres_coisas', 'out'),
    (292.18, 'vela', None, 'in'),
    # Os fariseus e a hortelã
    (294.76, 'biblia_luz', 'cap7@4', 'in'),
    (299.90, 'horta', 'v_mt23_23', 'dir'),
    (311.40, 'hortela', None, 'in'),
    (313.96, 'cominho', None, 'in'),
    (315.64, 'raios_luz', None, 'in'),
    (321.62, 'vela', None, 'in'),
    (324.16, 'vela', 'deveis', 'in'),
    (327.94, 'pergaminho', None, 'out'),
    (331.76, 'orando', None, 'in'),
    (337.90, 'pobre', None, 'in'),
    (341.60, 'templo_ruinas', None, 'in'),
    (345.86, 'orando_so', 'v_lc18_12', 'in'),
    (354.20, 'ouro', None, 'in'),
    (358.32, 'multidao', None, 'out'),
    # A igreja: dar com alegria
    (361.72, 'nascer_sol', 'cap8@4', 'in'),
    (366.02, 'pergaminho', None, 'in'),
    (370.66, 'biblia_paginas', None, 'in'),
    (377.58, 'cruz', None, 'in'),
    (383.94, 'biblia_luz', 'v_2co9_7', 'in'),
    (401.46, 'maos_dando', None, 'in'),
    (405.62, 'familia_mesa', None, 'in'),
    (408.26, 'colheita', None, 'dir'),
    (413.22, 'livro_antigo', 'v_1co16_2', 'in'),
    (421.38, 'repartir', None, 'in'),
    # O que a Bíblia condena
    (425.20, 'biblia_vela', None, 'in'),
    (430.54, 'maos_moedas', None, 'in'),
    (434.20, 'oracao_maos', None, 'in'),
    (439.12, 'idoso', None, 'in'),
    (444.06, 'dinheiro_conta', None, 'in'),
    (446.16, 'negocio', None, 'out'),
    # Conclusão
    (450.72, 'leao', 'porque1', 'in'),
    (454.68, 'repartir', 'porque2', 'in'),
    (458.74, 'hortela', 'porque3', 'in'),
    (463.88, 'pobre', None, 'out'),
    (466.42, 'campo_por_do_sol', None, 'in'),
    (470.56, 'coracao_maos', None, 'in'),
    (475.10, 'ceu_noite', 'comentario', 'in'),
    (479.40, 'ceu_noite', 'final', 'out'),
]
FIM = 485.0

# capítulos (para a descrição do YouTube e os cartões)
CAPITULOS = [
    (0.00, 'O silêncio dos evangelhos'),
    (38.54, 'Abraão e Melquisedeque'),
    (77.74, 'O dízimo não era dinheiro'),
    (109.88, 'A herança dos levitas'),
    (156.28, 'Malaquias 3 e a casa do tesouro'),
    (203.04, 'Jesus era da tribo errada'),
    (263.82, 'O imposto do templo'),
    (294.76, 'Os fariseus e a hortelã'),
    (361.72, 'Deus ama quem dá com alegria'),
    (425.20, 'O que a Bíblia condena'),
]
