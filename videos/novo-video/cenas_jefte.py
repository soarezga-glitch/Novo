"""Roteiro visual de "Por Que Jefté Sacrificou Sua Única Filha?" (estilo papel cor de areia).

Cada cena começa na frase da narração indicada em ÂNCORA (as primeiras palavras da frase);
o tempo é achado sozinho na transcrição. Ícones e palavras-chave seguem o formato de cenas_dizimo.py.
"""
import os, json, re, unicodedata
from icones import R, N, G, O, P, S, B, T

AQUI = os.path.dirname(os.path.abspath(__file__))
TRANS = os.path.join(AQUI, '..', 'jefte', 'audio', 'transcricao.json')

I = lambda nome, rot='', trig=None, **op: (nome, rot, trig, op)

ROTEIRO = [
    ('existe uma porta', None, [I('porta')], []),
    ('um general volta', None, [I('general', 'o general', None), I('espada', 'a guerra', 'guerra'), I('dez', 'vinte cidades', 'vinte', texto='20')], ['vinte cidades']),
    ('e quando ele chega', None, [I('porta', '', None), I('filha', 'a filha', 'filha')], ['única filha']),
    ('e naquele instante', None, [I('general', 'Jefté', None), I('pergaminho', 'a promessa', 'promessa')], ['promessa']),
    ('esse homem se chamava', None, [I('general', 'Jefté', None)], ['~Jefté', 'mais triste']),
    ('ela levanta duas perguntas', None, [I('interrogacao'), I('altar', 'o altar', 'altar'), I('monte', 'Moriá', 'Moriá')], ['sacrificou', 'silêncio']),
    ('hoje a gente vai olhar', None, [I('biblia', '', None), I('cruz', 'Jesus', 'Jesus')], ['honestidade', '~Jesus']),
    ('aqui no noites', None, [I('lamparina')], ['~Noites Bíblicas']),
    # Juízes 10
    ('a história de jefté não começa', 'Juízes 10', [I('livro', 'Juízes', None, cor=N)], ['um capítulo antes']),
    ('então tornaram os filhos', 'Juízes 10:6', [I('idolo', 'baalins', 'baalins'), I('idolo', 'Astarote', 'Astarote'), I('idolo', 'Moabe', 'Moabe'), I('idolo', 'Amom', 'Amom')], ['deixaram o Senhor']),
    ('repare na lista', None, [I('dez', 'sete deuses', 'Sete', texto='7', cor=R), I('idolo', 'Moabe', 'Moabe'), I('idolo', 'Amom', 'Amom')], ['~Moabe', '~Amom']),
    ('o resultado veio logo', None, [I('calendario', 'dezoito anos', 'dezoito', texto='18'), I('mapa_rios', 'Gileade', 'Gileade')], ['dezoito anos']),
    ('dezoito anos uma criança', None, [I('pessoa', 'criança', None, cor=O, pequeno=True), I('pessoa', 'adulto', 'adulta', cor=N)], ['geração inteira']),
    ('até que o povo', None, [I('pessoa', '', None, cor=T), I('pessoa', '', None, cor=G), I('pessoa', '', None, cor=P, veu=True)], ['Contra ti pecamos']),
    ('andai e clamai', 'Juízes 10:14', [I('idolo', '', None, x='escolhestes')], ['clamai aos deuses']),
    ('mas o povo não desistiu', None, [I('idolo', 'deuses estrangeiros', 'tiraram', x='servir'), I('coracao', 'Deus se angustiou', 'angustiou')], ['se angustiou']),
    ('deus sofreu com', None, [I('coracao')], ['~Pai']),
    # deuses que pediam filhos
    ('para entender o que vai acontecer', None, [I('altar')], ['religião']),
    ('o deus nacional dos amonitas', '1 Reis 11:5', [I('idolo', 'Milcom', None), I('altar', 'Moloque', 'Moloque')], ['~Milcom', '~Moloque']),
    ('do outro lado em moabe', None, [I('idolo', 'Quemós', None), I('estela', 'Pedra Moabita', 'arqueologia')], ['~Quemós', '~Estela de Mesa']),
    ('em segundo reis', '2 Reis 3:27', [I('cidade', 'a muralha', 'cercado'), I('coroa', 'rei de Moabe', 'rei'), I('altar', 'holocausto', 'holocausto')], ['filho primogênito']),
    ('era assim que aqueles povos', None, [I('altar'), I('balanca', 'sacrifício x favor', 'caro')], ['mais caro']),
    ('isso não era uma ideia', None, [I('idolo', '', None), I('idolo', '', None)], ['religião normal']),
    # Jefté
    ('é nesse ambiente', 'Juízes 11:1', [I('general', 'Jefté', 'valente')], ['~Jefté', 'valente']),
    ('valente mas filho', None, [I('pessoa', '', None, cor=N), I('pessoa', '', None, cor=G), I('pessoa', '', None, cor=B), I('porta', 'expulso', 'expulsaram', x='@+0.6')], ['expulsaram']),
    ('não herdarás', 'Juízes 11:2', [I('porta', '', None, x='@+1.0')], ['outra mulher']),
    ('imagine esse menino', None, [I('pessoa', '', None, cor=S, pequeno=True)], ['um erro']),
    ('jefté fugiu', 'Juízes 11:3', [I('tenda', 'Tobe', 'Tobe'), I('pessoa', 'homens levianos', 'levianos', cor=S), I('espada', '', 'força')], ['~Tobe', 'homens levianos']),
    ('então pense no homem', None, [I('general', '', None), I('idolo', '', 'povos')], ['longe da Palavra']),
    ('um dia o exército', None, [I('espada', 'Amom', None), I('cidade', 'Mizpá', 'Mizpá')], ['ninguém se apresentou']),
    ('então os anciãos', None, [I('pessoa', 'anciãos', None, cor=S), I('pessoa', '', None, cor=B), I('tenda', 'Tobe', 'Tobe')], ['orgulho']),
    ('a resposta de jefté', 'Juízes 11:7', [I('general', '', None), I('coracao', 'ferida aberta', 'ferida')], ['me expulsaram']),
    ('e então ele negocia', None, [I('pergaminho', 'o contrato', None), I('coroa', 'chefe de todos', 'chefe')], ['chefe de todos']),
    ('os anciãos aceitam', 'Juízes 11:10', [I('pergaminho')], ['testemunha']),
    ('repare como tudo', None, [I('balanca', 'isso por aquilo', None)], ['contrato']),
    # a carta
    ('antes de ir para a guerra', None, [I('pergaminho', 'mensageiros', None), I('coroa', 'rei de Amom', 'rei', cor=P)], ['inteligente']),
    ('o rei responde', None, [I('mapa_rios', 'a terra', 'Arnom')], ['~Arnom', '~Jaboque']),
    ('e jefté responde com uma carta', 'Juízes 11:12-28', [I('pergaminho', 'a carta', None), I('coroa', 'Edom', 'Edom', cor=R, x='não'), I('coroa', 'Moabe', 'Moabe', cor=G, x='volta')], ['detalhes']),
    ('depois pediu passagem', None, [I('coroa', 'Seom', 'Seom', cor=B), I('espada', 'atacou', 'atacou')], ['amorreus']),
    ('e jefté ainda pergunta', 'Juízes 11:26', [I('calendario', 'trezentos anos', 'trezentos', texto='300')], ['trezentos anos']),
    ('é um argumento brilhante', None, [I('pergaminho')], ['brilhante']),
    ('não possuirias', 'Juízes 11:24', [I('idolo', 'Quemós', 'Quemós')], ['~Quemós']),
    ('repare em duas coisas', None, [I('idolo', 'deus de Moabe', 'Moabe'), I('coroa', 'rei de Amom', 'Amom', cor=P)], ['~Quemós']),
    ('a segunda é a mais grave', None, [I('idolo', 'Quemós', 'Quemós'), I('idolo', 'Milcom', 'Milcom'), I('interrogacao', '', 'prateleira')], ['só mais um deus']),
    ('e mesmo assim no fim', 'Juízes 11:27', [I('balanca', 'o Senhor é juiz', 'juiz')], ['juiz']),
    ('jefté sabia os fatos', None, [I('livro', 'os fatos', None, cor=N), I('coracao', 'o coração de Deus', 'coração')], ['coração de Deus']),
    ('o rei de amom não ouviu', None, [I('espada')], ['inevitável']),
    # o voto
    ('e agora preste muita atenção', 'Juízes 11:29', [I('pomba', 'o Espírito do Senhor', 'Espírito')], ['ordem']),
    ('primeiro o espírito', None, [I('pomba', '', None), I('general', '', 'marchando')], ['já estava']),
    ('e só depois disso', 'Juízes 11:30-31', [I('pergaminho', 'o voto', 'promessa')], ['holocausto']),
    ('ninguém pediu esse voto', None, [I('pomba', '', None), I('balanca', 'comprar a vitória', 'comprar')], ['de graça']),
    ('e a palavra holocausto', None, [I('altar', 'ôlá', None), I('dez', 'subir', 'subir', texto='↑', cor=O)], ['~ôlá', 'sobe inteiro']),
    ('e tem mais um detalhe', None, [I('porta', '', None), I('ovelha', 'um animal?', 'ovelha', x='curral'), I('pessoa', 'uma pessoa', 'pessoa', cor=S)], ['uma pessoa']),
    ('muitos estudiosos acreditam que jefté', None, [I('pessoa', 'um servo?', 'servo', cor=S)], ['nunca imaginou']),
    ('a batalha acontece', 'Juízes 11:32-33', [I('espada', '', None), I('dez', 'vinte cidades', 'vinte', texto='20'), I('calendario', 'fim da opressão', 'opressão', texto='18', x='@+0.8')], ['vinte cidades']),
    ('e então jefté volta', None, [I('porta', 'Mizpá', None)], ['~Mizpá']),
    ('vindo pois', 'Juízes 11:34', [I('porta', '', None), I('filha', 'a filha', 'filha'), I('tamborim', 'adufes', 'adufes')], ['única']),
    ('adufes são tamborins', None, [I('tamborim', '', None), I('filha', '', 'feliz')], ['feliz']),
    ('e a bíblia faz questão', None, [I('filha', 'a única', None)], ['única']),
    ('e aqui o narrador', None, [I('interrogacao')], ['Única']),
    # Moriá
    ('toma agora o teu filho', 'Gênesis 22:2', [I('monte', 'Moriá', 'Moriá'), I('pessoa', 'Abraão', None, cor=N), I('pessoa', 'Isaque', 'Isaque', cor=O, pequeno=True)], ['único filho']),
    ('abraão um pai', None, [I('pessoa', 'um pai', None, cor=N), I('pessoa', 'um filho', 'filho', cor=O, pequeno=True), I('altar', 'um holocausto', 'holocausto')], []),
    ('o autor de juízes quer', None, [I('monte', 'Moriá', None), I('general', 'Jefté', 'Jefté')], ['~Moriá']),
    ('lembra como foi', 'Gênesis 22', [I('monte', '', None), I('lenha', 'a lenha', 'lenha'), I('interrogacao', '', 'cordeiro')], ['onde está o cordeiro']),
    ('e abraão respondeu', 'Gênesis 22:8', [I('altar', '', None, fogo=False)], ['Deus proverá']),
    ('quando abraão levantou', None, [I('faca', 'a faca', 'faca'), I('carneiro', 'o carneiro', 'carneiro')], ['proveu']),
    ('o livro de hebreus conta', 'Hebreus 11:19', [I('livro', 'Hebreus 11', None, cor=N)], ['ressuscitar']),
    ('e tem um detalhe ainda mais bonito', None, [I('livro', 'tradução grega', None, cor=G), I('cruz', 'Filho unigênito', 'Jesus')], ['~unigênito']),
    ('dois pais', None, [I('pessoa', 'Abraão', None, cor=N), I('general', 'Jefté', 'Dois')], ['opostos']),
    # não tornarei atrás
    ('quando jefté vê a filha', 'Juízes 11:35', [I('general', '', None), I('filha', '', 'filha')], ['não tornarei atrás']),
    ('repare ele fala', None, [I('interrogacao')], ['não existisse saída']),
    ('a lei de moisés tinha', 'Levítico 27', [I('livro', 'Levítico 27', None, cor=G), I('moeda', 'prata', 'prata', letra='$')], ['resgatada']),
    ('um homem adulto', 'Levítico 27:3-8', [I('moeda', 'homem', 'homem', letra='50'), I('moeda', 'mulher', 'mulher', letra='30'), I('moeda', 'moça', 'moça', letra='10')], ['dez siclos']),
    ('e em levítico capítulo cinco', 'Levítico 5:4-6', [I('pergaminho', 'jura sem pensar', 'jura'), I('ovelha', 'oferta pelo pecado', 'oferta')], ['confessar']),
    ('e acima de tudo', None, [I('altar', '', None, x='proibia')], ['proibia']),
    ('os antigos mestres', None, [I('pessoa', 'o sacerdote', 'sacerdote', cor=N, chapeu=True), I('interrogacao', '', 'ninguém')], ['onde estava o sacerdote']),
    ('então por que jefté diz', None, [I('tenda', 'longe da lei', 'lei'), I('coroa', 'orgulho', 'orgulho', cor=R)], ['orgulho']),
    ('a bíblia não diz qual', None, [I('coracao')], ['coração daquele homem']),
    # dois meses
    ('e aí acontece a parte', None, [I('filha')], ['não negocia']),
    ('pai meu', 'Juízes 11:36', [I('filha', '', None), I('general', '', 'vingou')], []),
    ('ela não grita', None, [I('filha')], ['um pedido']),
    ('deixa-me por dois meses', 'Juízes 11:37', [I('monte', 'os montes', 'montes'), I('calendario', 'dois meses', 'dois', texto='2')], ['virgindade']),
    ('repare ela não diz', None, [I('filha', '', None)], ['virgindade']),
    ('por isso alguns estudiosos', None, [I('tabernaculo', 'consagrada a Deus', 'consagrada')], ['não foi morta']),
    ('outros respondem', None, [I('pessoa', 'sem filhos', 'filhos', cor=P, veu=True, x='desaparecer')], ['desaparecer da história']),
    ('e o texto termina assim', 'Juízes 11:39', [I('livro', 'Juízes 11', None, cor=N)], []),
    ('só isso', None, [I('altar', 'altar', 'altar', fogo=False, x='@+0.4'), I('lenha', 'lenha', 'lenha', x='@+0.4'), I('faca', 'faca', 'faca', x='@+0.4')], ['se cala']),
    # estudiosos
    ('e como esse silêncio', None, [I('lamparina'), I('livro', '', None, cor=B)], ['séculos']),
    ('durante muito tempo', None, [I('pergaminho', 'Flávio Josefo', 'Josefo')], ['~Flávio Josefo', 'nem era agradável a Deus']),
    ('séculos depois na idade média', None, [I('pergaminho', 'Ibn Ezra', 'Ibn'), I('pergaminho', 'Kimchi', 'Kimchi')], ['~Idade Média']),
    ('alguns chegam a dizer', None, [I('dez', 'a letra "ou"', 'ou', texto='ou', cor=N)], ['"ou"']),
    ('mas é justo dizer', None, [I('balanca')], ['forçada']),
    ('os dois lados são sérios', None, [I('balanca')], ['não fecha a questão']),
    ('mas tem uma coisa que ele fecha', None, [I('biblia')], ['mais importa']),
    # por que Deus não impediu
    ('se jefté cumpriu o voto', None, [I('monte', 'Moriá', 'Abraão'), I('general', 'Gileade', None)], []),
    ('pense na diferença', None, [I('monte', '', None), I('faca', '', 'faca'), I('carneiro', '', 'parou')], ['parou a faca']),
    ('em gileade deus não pediu', None, [I('pomba', '', 'Espírito'), I('pergaminho', 'o negócio', 'negócio', x='nunca')], ['nunca aceitou']),
    ('e a bíblia não deixa nenhuma dúvida', None, [I('biblia')], ['nenhuma dúvida']),
    ('na lei deus diz', 'Levítico 18:21', [I('altar', 'Moloque', None, x='Moloque')], ['~Moloque']),
    ('em deuteronômio', 'Deuteronômio 12:31', [I('idolo', '', None, x='queimaram')], []),
    ('e em jeremias', 'Jeremias 7:31', [I('coracao', '', 'coração')], ['nem me subiu ao coração']),
    ('nem me subiu', None, [I('coracao')], ['nunca nasceu']),
    ('se jefté tirou a vida', None, [I('idolo', 'religião de Amom', 'Amom')], ['religião de Amom']),
    ('e o silêncio do livro', None, [I('livro', 'Juízes', None, cor=N)], ['retrato']),
    ('naqueles dias não havia rei', 'Juízes 21:25', [I('coroa', 'sem rei', None, x='rei')], ['cada um']),
    # Chibolete
    ('e o próprio jefté colhe', None, [I('general', '', None)], ['colhe']),
    ('logo depois da vitória', 'Juízes 12:1', [I('pessoa', 'Efraim', 'Efraim', cor=G), I('pessoa', '', 'reclamar', cor=G), I('altar', 'queimar a casa', 'queimar')], ['queimar a tua casa']),
    ('queimar a casa dele', None, [I('porta', '', None)], ['luto']),
    ('jefté responde com a espada', 'Juízes 12:5-6', [I('espada', '', None), I('rio', 'Jordão', 'Jordão'), I('balao', '"Chibolete"', 'Chibolete')], ['~Chibolete']),
    ('e por causa de uma palavra', None, [I('dez', 'mortos', 'quarenta', texto='42 mil', cor=R)], ['quarenta e dois mil']),
    ('jefté julgou israel', 'Juízes 12:7', [I('calendario', 'seis anos', 'seis', texto='6')], ['seis anos']),
    # Hebreus 11
    ('mesmo assim o nome', 'Hebreus 11:32', [I('livro', 'Hebreus 11', None, cor=N)], ['heróis da fé']),
    ('e que mais direi', 'Hebreus 11:32', [I('livro', 'Hebreus 11', None, cor=N)], []),
    ('olhe para a companhia', None, [I('pessoa', 'Baraque', 'Baraque', cor=T), I('pessoa', 'Gideão', 'Gideão', cor=G), I('pessoa', 'Sansão', 'Sansão', cor=O), I('coroa', 'Davi', 'Davi', cor=R)], []),
    ('nenhum deles foi perfeito', 'Hebreus 11:33-34', [I('espada', '', None), I('coracao', 'pela fé', 'fé')], ['pela fé']),
    ('jefté é lembrado', None, [I('balanca', 'o Senhor é juiz', 'juiz')], ['verdadeiro juiz']),
    ('deus usar uma pessoa', None, [I('pessoa', '', None, cor=S)], ['não significa']),
    # encerramento
    ('e tem um último detalhe', 'Juízes 11:40', [I('pessoa', '', 'filhas', cor=P, veu=True), I('pessoa', '', 'filhas', cor=R, veu=True), I('pessoa', '', 'filhas', cor=T, veu=True), I('calendario', 'quatro dias', 'quatro', texto='4')], ['quatro dias']),
    ('a palavra traduzida como lamentar', 'Juízes 5:11', [I('tamborim', 'o cântico de Débora', 'Débora')], ['recontar']),
    ('e repare ela nunca recebe', None, [I('general', 'tem nome', 'pai'), I('filha', 'sem nome', 'nome')], ['Foi dela']),
    ('e talvez você precise', None, [I('coracao')], ['duas coisas']),
    ('primeiro uma promessa', None, [I('pergaminho', 'promessa no desespero', 'promessa'), I('coracao', 'livre', 'livre')], ['não é um deus que precisa ser comprado']),
    ('segundo a ideia', None, [I('lamparina', 'a crise revela', 'revela')], ['A crise só revela']),
    ('e aquela palavra único', None, [I('monte', '', None), I('cruz', 'outra colina', 'colina')], ['outra colina']),
    ('o deus que nunca pediu', None, [I('cruz', 'o Filho único', 'Filho')], ['amou o mundo']),
    ('no monte moriá deus proveu', None, [I('carneiro', 'Moriá', None), I('cruz', 'Calvário', 'Calvário')], ['proveu']),
    ('se esse vídeo falou', None, [I('balao', 'comente', 'comentários')], ['Deus não precisa ser comprado']),
    ('fica em paz', None, [I('lamparina')], ['~Noites Bíblicas']),
]

CORRIGE = {
    'Jephthé': 'Jefté', 'Jefthé': 'Jefté', 'Jephté': 'Jefté', 'Jefte': 'Jefté', 'Tobi': 'Tobe', 'Mizpa': 'Mizpá', 'Mispá': 'Mizpá',
    'Amon': 'Amom', 'Amon,': 'Amom,', 'Quemos': 'Quemós', 'Kemos': 'Quemós', 'Ola': 'ôlá', 'Shibolete': 'Chibolete', 'Chibolet': 'Chibolete',
    'Monoguenes': 'mônoguenês', 'Ibn': 'Ibn', 'Esra': 'Ezra', 'Ésra': 'Ezra', 'Kimshi': 'Kimchi', 'Kimki': 'Kimchi',
}
CORRIGE_SEQ = []


# ---------------------------------------------------------------- âncoras → tempos
def _n(w):
    w = unicodedata.normalize('NFD', w.lower())
    w = ''.join(c for c in w if unicodedata.category(c) != 'Mn')
    return re.sub(r'[^a-z0-9-]', '', w)


def _resolve(ROTEIRO=ROTEIRO):
    segs = json.load(open(TRANS))
    ws = [(w['s'], _n(w['w'])) for s in segs for w in s['words']]
    ws = [(t, w) for t, w in ws if w]
    fim_audio = segs[-1]['end']
    cenas, pos = [], 0
    for anc, ref, ic, ch in ROTEIRO:
        alvo = [_n(x) for x in anc.split() if _n(x)]
        achou = None
        for k in (len(alvo), 3, 2):
            a = alvo[:k]
            for i in range(pos, len(ws) - len(a) + 1):
                if [w for _, w in ws[i:i + len(a)]] == a:
                    achou = i; break
            if achou is not None:
                break
        if achou is None:
            print('  aviso: âncora não achada:', anc)
            continue
        pos = achou + 1
        cenas.append([ws[achou][0] - 0.15, ref, ic, ch])
    out = []
    for k, (a, ref, ic, ch) in enumerate(cenas):
        b = cenas[k + 1][0] if k + 1 < len(cenas) else fim_audio + 2.0
        out.append((max(0.0, a if k else 0.0), b, ref, ic, ch))
    return out, fim_audio + 2.0


CENAS, FIM = _resolve() if os.path.exists(TRANS) else ([], 0)


def tempo(palavra, depois=0.0):
    """tempo (s) da primeira vez que a palavra é falada depois de 'depois'"""
    alvo = _n(palavra)
    for s in json.load(open(TRANS)):
        for w in s['words']:
            if w['s'] >= depois and _n(w['w']).startswith(alvo):
                return w['s']
    return depois
