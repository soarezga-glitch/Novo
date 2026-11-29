"""Roteiro visual do vídeo "Por que Jesus nunca cobrou o dízimo" (estilo papel cor de areia).

Cada cena: (início, fim, referência ou None, ícones, palavras-chave)
  ícone = (nome, rótulo, gatilho, opções)
    gatilho: palavra da narração que dispara o desenho (None = logo no início da cena)
    opções: argumentos do ícone + 'x': palavra que dispara um X vermelho por cima
  palavras-chave: trechos destacados na frase; com '~' na frente = etiqueta azul, sem = vermelha
"""
from icones import R, N, G, O, P, S, B, T

CENAS = [
    (0.0, 5.7, None, [('livro', '', None, {'cor': R}), ('livro', '', None, {'cor': N}), ('livro', '', None, {'cor': G}), ('livro', '', None, {'cor': B})], ['dízimo']),
    (5.7, 10.4, None, [('livro', 'Mateus', 'Mateus', {'cor': R, 'x': 'Marcos'}), ('livro', 'Marcos', 'Marcos', {'cor': N, 'x': 'Lucas'}),
                       ('livro', 'Lucas', 'Lucas', {'cor': G, 'x': 'João'}), ('livro', 'João', 'João', {'cor': B, 'x': '@+0.6'})], ['~Mateus', '~Marcos', '~Lucas', '~João']),
    (10.4, 15.9, None, [('pergaminho', '', None, {}), ('lupa', '', 'atenção', {}), ('interrogacao', '', 'pergunta', {})], ['silêncio']),
    (15.9, 25.2, None, [('tabuas', 'lei de Israel', 'lei', {}), ('cesto', 'nenhuma coleta', 'recolhendo', {})], ['dízimo', '~Filho de Deus']),
    (25.2, 33.0, None, 'linha_do_tempo', ['~Bíblia inteira']),
    (33.0, 38.5, None, [('biblia', '', None, {})], ['para sempre']),
    (38.5, 48.1, 'Gênesis 14', [('livro', 'Gênesis', None, {'cor': N}), ('espada', 'a batalha', 'batalha', {}), ('pessoa', 'Ló', 'Ló', {'cor': T, 'cajado': True})], ['dízimo', '~Gênesis 14']),
    (48.1, 58.0, 'Gênesis 14', [('coroa', 'rei de Salém', 'Melquisedeque', {}), ('calice', 'sacerdote', 'sacerdote', {}), ('dez', 'a décima parte', 'décima', {})], ['~Melquisedeque', 'décima parte']),
    (58.0, 65.3, None, [('pergaminho', 'lei escrita', None, {'x': 'escrita'}), ('moeda', 'cobrança', 'cobrança', {'x': '@+0.5'}), ('coracao', 'gratidão', 'gratidão', {})], ['voluntário', 'gratidão']),
    (65.3, 77.6, 'Gênesis 28', [('escada', 'Jacó', 'Jacó', {}), ('dez', 'o dízimo de tudo', 'dízimo', {}), ('coracao', 'espontâneo', 'espontâneos', {'cor': R})], ['~Jacó', 'espontâneos']),
    (77.6, 89.0, None, [('tenda', 'família nômade', 'família', {}), ('cidade', 'nação', 'nação', {}), ('tabuas', 'Levítico e Deuteronômio', 'Levítico', {})], ['nação organizada', '~estrutura precisa']),
    (89.0, 96.3, None, [('moeda', 'dinheiro?', 'dinheiro', {'x': '@+0.6'})], ['não era dinheiro']),
    (96.3, 101.8, None, [('trigo', 'cereal', 'cereal', {}), ('uva', 'vinho', 'vinho', {}), ('jarro', 'azeite', 'azeite', {}), ('roma', 'frutos', 'frutos', {}), ('ovelha', 'rebanhos', 'gado', {})], []),
    (101.8, 109.7, None, [('trigo', 'colheita', 'agrícola', {}), ('nota', 'salário', 'salários', {'x': 'conta'})], ['produção agrícola', '~salários']),
    (109.7, 115.7, 'Números 18', [('interrogacao', '', None, {}), ('livro', 'Números 18', 'Números', {'cor': G})], ['~Números']),
    (115.7, 125.0, 'Números 18', [('mapa12', 'as 12 tribos', None, {}), ('tabernaculo', 'o santuário', 'santuário', {})], ['~Levi', 'serviço do santuário']),
    (125.0, 132.2, None, [('pessoa', 'levita', None, {'cor': N, 'chapeu': True}), ('trigo', 'o dízimo', 'dízimo', {}), ('tabernaculo', 'serviço a Deus', 'serviço', {})], ['herança']),
    (132.2, 148.8, 'Deuteronômio 14', [('calendario', 'a cada 3 anos', 'três', {'texto': '3'}), ('pessoa', 'levita', 'Levita', {'cor': N, 'chapeu': True}),
                                       ('pessoa', 'estrangeiro', 'estrangeiro', {'cor': T, 'cajado': True}), ('pessoa', 'órfão', 'órfão', {'cor': O, 'pequeno': True}),
                                       ('pessoa', 'viúva', 'viúva', {'cor': P, 'veu': True})], ['segunda função']),
    (148.8, 156.1, None, [('tabernaculo', 'sustento ministerial', 'sustento', {}), ('escudo', 'proteção social', 'proteção', {})], ['sustento ministerial', '~proteção social']),
    (156.1, 166.0, 'Malaquias 3:8-10', [('livro', 'Malaquias', None, {'cor': P}), ('celeiro', 'depósitos vazios', 'depósitos', {})], ['colapso', 'vazios']),
    (166.0, 177.8, None, [('pessoa', 'levitas', 'Levitas', {'cor': N, 'chapeu': True}), ('trigo', 'no campo', 'campo', {}), ('pessoa', 'viúvas', 'viúvas', {'cor': P, 'veu': True})], ['abandonado o serviço', 'desamparados']),
    (177.8, 186.5, 'Malaquias 3:10', [('celeiro', 'Casa do Tesouro', 'Tesouro', {'vazio': False}), ('trigo', 'grãos', 'grãos', {}), ('jarro', 'azeite', 'azeite', {}), ('uva', 'vinho', 'vinho', {})], ['~Casa do Tesouro']),
    (186.5, 193.3, None, [('nuvem', 'chuva no tempo certo', 'janelas', {}), ('trigo', 'colheita', 'agrícola', {})], ['janelas do céu']),
    (193.3, 202.9, None, [('moeda', 'enriquecimento', 'enriquecimento', {'x': '@+0.6'}), ('corrente', 'aliança rompida', 'aliança', {})], ['restaurar uma aliança']),
    (202.9, 208.4, None, [('livro', '', None, {'cor': R}), ('livro', '', None, {'cor': N}), ('livro', '', None, {'cor': G}), ('livro', '', None, {'cor': B})], ['completamente diferente']),
    (208.4, 217.3, None, [('pessoa', 'levitas', 'Levitas', {'cor': N, 'chapeu': True}), ('pessoa', 'filhos de Arão', 'Arão', {'cor': R, 'chapeu': True}), ('cesto', 'o dízimo', 'dízimo', {})], ['apenas', '~os Levitas']),
    (217.3, 232.2, None, [('coroa', 'tribo de Judá', 'Judá', {'cor': R}), ('cidade', 'Galileia', 'Galileia', {}), ('tabuas', 'lei de Moisés', 'violando', {'x': '@+0.7'})], ['~Judá', 'violando']),
    (232.2, 238.1, 'Hebreus 7:5,14', [('livro', 'Hebreus 7', None, {'cor': N})], ['explícito']),
    (238.1, 252.8, 'Lucas 8:1-3', [('pessoa', 'Maria Madalena', 'mulheres', {'cor': P, 'veu': True}), ('pessoa', 'Joana', 'mulheres', {'cor': R, 'veu': True}),
                                   ('pessoa', 'Susana', 'mulheres', {'cor': T, 'veu': True}), ('bolsa', 'seus próprios bens', 'bens', {})], ['necessidades materiais', 'próprios bens']),
    (252.8, 263.7, 'João 12:6 · 13:29', [('bolsa', 'bolsa comum', 'bolsa', {}), ('pao', 'ajudar os pobres', 'pobres', {}), ('coracao', 'voluntário', 'voluntário', {})], ['voluntário']),
    (263.7, 273.1, 'Mateus 17:24-27', [('duas_moedas', 'duas dracmas', 'dracmas', {}), ('interrogacao', '', 'perguntam', {})], ['~duas dracmas']),
    (273.1, 285.5, 'Êxodo 30', [('tabernaculo', 'imposto do templo', 'imposto', {}), ('livro', 'Êxodo 30', 'Êxodo', {'cor': O}), ('coroa', 'Filho do dono da casa', 'filho', {})], ['não era o dízimo', '~isento']),
    (285.5, 294.7, None, [('trigo', 'dízimo', 'Dízimo', {}), ('moeda', 'imposto do templo', 'imposto', {}), ('presente', 'oferta voluntária', 'oferta', {})], ['três coisas distintas']),
    (294.7, 306.5, 'Mateus 23:23 · Lucas 11:42', [('livro', 'Mateus 23', 'Mateus', {'cor': R}), ('livro', 'Lucas 11', 'Lucas', {'cor': G})], ['dois momentos']),
    (306.5, 321.5, None, [('hortela', 'hortelã', 'hortelã', {}), ('cominho', 'cominho', 'cominho', {}), ('balanca', 'justiça', 'justiça', {}), ('coracao', 'misericórdia', 'misericórdia', {})],
     ['~fariseus', 'justiça', 'misericórdia', 'fé', 'amor de Deus']),
    (321.5, 327.8, 'Mateus 23:23', [('balanca', '', None, {})], ['sem omitir aquelas']),
    (327.8, 341.5, None, [('hortela', 'detalhe externo', 'detalhe', {}), ('pessoa', 'o próximo', 'sofrimento', {'cor': S})], ['inversão de valores', '~sofrimento do próximo']),
    (341.5, 352.1, 'Lucas 18:9-14', [('pessoa', 'fariseu', 'fariseu', {'cor': N, 'chapeu': True}), ('pessoa', 'publicano', 'publicano', {'cor': S})], ['sem justificação']),
    (352.1, 361.6, None, [('trofeu', 'troféu', 'troféu', {})], ['troféu', '~acima dos outros']),
    (361.6, 370.6, 'Atos', [('chama', 'a igreja nasce', 'igreja', {}), ('dez', 'dízimo', 'desaparece', {'x': '@+0.5'})], ['desaparece']),
    (370.6, 383.9, 'Hebreus 7', [('livro', 'Hebreus 7', 'Hebreus', {'cor': N}), ('cruz', 'sacerdócio de Cristo', 'Cristo', {})], ['~Hebreus', 'superior']),
    (383.9, 392.4, '2 Coríntios 9:7', [('pergaminho', 'carta de Paulo', None, {})], ['~nova aliança']),
    (392.4, 401.4, '2 Coríntios 9:7', [('coracao', '', 'coração', {})], ['coração', 'alegria']),
    (401.4, 413.1, None, [('dez', 'percentual imposto', 'percentual', {'cor': S, 'x': 'medo'}), ('coracao', 'generosidade', 'generosidade', {})], ['liberdade', '~generosidade']),
    (413.1, 425.1, '1 Coríntios 16:2', [('calendario', 'primeiro dia', 'primeiro', {}), ('pao', 'partilhar', 'partilhar', {})], ['~primeiro dia da semana', 'partilhar mais']),
    (425.1, 439.0, None, [('dez', 'com gratidão', 'separar', {}), ('coracao', 'segundo a consciência', 'consciência', {})], ['não é', '~gratidão']),
    (439.0, 450.6, None, [('cadeado', 'culpa e medo', 'medo', {}), ('barraca', 'fé como comércio', 'comércio', {'x': 'retorno'})], ['culpa e medo', 'comércio']),
    (450.6, 466.3, None, [('coroa', 'tribo de Judá', 'tribo', {'cor': R}), ('coracao', 'generosidade', 'generosidade', {}), ('hortela', 'folhas de hortelã', 'hortelã', {})], ['~tribo errada', 'generosidade voluntária']),
    (466.3, 475.0, None, [('coracao', '', 'coração', {})], ['coração', '~liberdade', '~compaixão', '~amor sincero']),
    (475.0, 480.5, None, [('balao', 'deixe nos comentários', None, {})], ['~comentários']),
]
FIM = 480.5

# palavras que a transcrição ouviu errado → como devem aparecer escritas (None = remove a palavra)
CORRIGE = {
    'Melchisedec': 'Melquisedeque', 'despogos': 'despojos', 'Jacob': 'Jacó', 'nomade': 'nômade', 'propias': 'próprias',
    'Malachias': 'Malaquias', 'David': 'Davi', 'exo': 'Êxodo', 'dráquimas': 'dracmas', 'Ortellan': 'hortelã', 'Cominho': 'cominho',
    'Paul': 'Paulo', 'recebos': 'recibos', 'Ministério': 'ministério', 'Ministério?': 'ministério?', 'números,': 'Números,',
    'Levítico.': 'levítico.', 'Cartas': 'cartas',
    'Apóstolos.': 'apóstolos.', 'Evangelho': 'evangelho', 'Pra': 'Para',
}
# sequências de palavras (como a transcrição ouviu, sem pontuação e em minúsculas) → palavras certas
CORRIGE_SEQ = [
    (('misturá-las', 'de', 'era'), ('Misturá-las', 'gera')),
    (('segundo', 'o', 'tiver'), ('segundo', 'tiver')),
    (('jesus', 'as'), ('Jesus', 'às')),
    (('segunda', 'coríntios'), ('2', 'Coríntios')),
    (('primeira', 'coríntios'), ('1', 'Coríntios')),
    (('novo', 'testamento'), ('Novo', 'Testamento')),
]
