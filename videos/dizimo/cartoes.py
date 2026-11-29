"""Cartões em PNG transparente (1920x1080) para o vídeo do dízimo.

uso: python3 -I cartoes.py   (gera tudo em cartoes/)
"""
import os
from PIL import Image, ImageDraw, ImageFont, ImageFilter

AQUI = os.path.dirname(os.path.abspath(__file__))
FONTES = os.path.join(AQUI, 'fontes')
SAIDA = os.path.join(AQUI, 'cartoes')
W, H = 1920, 1080
CREME = (244, 232, 205, 255)
OURO = (222, 172, 86, 255)
OURO_ESC = (160, 112, 48, 255)


def fonte(nome, tam, peso=None):
    f = ImageFont.truetype(os.path.join(FONTES, nome), tam)
    if peso:
        try:
            f.set_variation_by_axes([peso])
        except Exception:
            pass
    return f


def serif(t, p=500): return fonte('cormorant.ttf', t, p)
def italico(t, p=500): return fonte('cormorant-italic.ttf', t, p)
def titulo(t, p=600): return fonte('cinzel.ttf', t, p)


def quebra(d, texto, f, larg):
    linhas, cur = [], ''
    for w in texto.split():
        t = (cur + ' ' + w).strip()
        if d.textlength(t, font=f) <= larg:
            cur = t
        else:
            linhas.append(cur); cur = w
    if cur:
        linhas.append(cur)
    return linhas


def centro(d, y, txt, f, cor, cx=W / 2):
    d.text((cx - d.textlength(txt, font=f) / 2, y), txt, font=f, fill=cor)


def com_sombra(img):
    """sombra suave atrás do texto para ler sobre qualquer fundo"""
    a = img.split()[3]
    sombra = Image.new('RGBA', img.size, (0, 0, 0, 0))
    sombra.putalpha(a.filter(ImageFilter.GaussianBlur(10)).point(lambda v: int(v * 0.85)))
    preto = Image.new('RGBA', img.size, (8, 5, 2, 255))
    preto.putalpha(sombra.split()[3])
    return Image.alpha_composite(preto, img)


def ornamento(d, y, larg=360):
    cx = W / 2
    d.line((cx - larg, y, cx - 26, y), fill=OURO_ESC, width=2)
    d.line((cx + 26, y, cx + larg, y), fill=OURO_ESC, width=2)
    d.polygon([(cx, y - 11), (cx + 11, y), (cx, y + 11), (cx - 11, y)], fill=OURO)


def versiculo(nome, texto, ref):
    img = Image.new('RGBA', (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(img)
    tam = 74
    while True:
        f = italico(tam); linhas = quebra(d, f'“{texto}”', f, 1400)
        if len(linhas) * tam * 1.28 < 560 or tam <= 50:
            break
        tam -= 4
    lh = tam * 1.28
    bloco = len(linhas) * lh + 130
    y = (H - bloco) / 2
    ornamento(d, y - 30)
    for i, l in enumerate(linhas):
        centro(d, y + i * lh, l, f, CREME)
    yref = y + len(linhas) * lh + 40
    centro(d, yref, ref.upper(), titulo(44), OURO)
    ornamento(d, yref + 95)
    com_sombra(img).save(os.path.join(SAIDA, nome + '.png'))


def capitulo(nome, n, texto):
    img = Image.new('RGBA', (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(img)
    centro(d, 400, f'CAPÍTULO {n}', titulo(46, 500), OURO)
    ornamento(d, 480, 300)
    f = titulo(96, 700)
    while d.textlength(texto.upper(), font=f) > 1700:
        f = titulo(f.size - 6, 700)
    centro(d, 520, texto.upper(), f, CREME)
    com_sombra(img).save(os.path.join(SAIDA, nome + '.png'))



def bloco(nome, linhas, y0=None):
    """linhas: (texto, fonte, cor, espaço depois); centralizado na vertical"""
    img = Image.new('RGBA', (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(img)
    alt = sum(f.size + esp for _t, f, _c, esp in linhas)
    y = (H - alt) / 2 if y0 is None else y0
    for txt, f, cor, esp in linhas:
        if txt == '---':
            ornamento(d, y + f.size / 2, 340)
        else:
            while d.textlength(txt, font=f) > 1760:
                f = ImageFont.truetype(f.path, f.size - 4)
            centro(d, y, txt, f, cor)
        y += f.size + esp
    com_sombra(img).save(os.path.join(SAIDA, nome + '.png'))


def abertura(nome):
    bloco(nome, [('POR QUE JESUS', titulo(110, 700), CREME, 20), ('NUNCA COBROU', titulo(110, 700), CREME, 20),
                 ('O DÍZIMO?', titulo(150, 800), OURO, 40), ('---', titulo(30), OURO, 30),
                 ('De Gênesis às cartas dos apóstolos', italico(56), CREME, 0)])


def colunas(nome, cols, titulo_topo=None):
    img = Image.new('RGBA', (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(img)
    n = len(cols)
    if titulo_topo:
        centro(d, 400, titulo_topo, titulo(54, 600), OURO)
    for i, (t1, t2) in enumerate(cols):
        cx = W * (i + 0.5) / n
        f = titulo(72 if n <= 3 else 66, 700)
        linhas = t1.split('\n')
        for j, l in enumerate(linhas):
            centro(d, 540 + j * 84, l, f, CREME, cx)
        centro(d, 540 + len(linhas) * 84 + 20, t2, italico(46), OURO, cx)
    fundo = 540 + max(len(a.split('\n')) * 84 + (80 if b else 0) for a, b in cols)
    for i in range(1, n):
        d.line((W * i / n, 520, W * i / n, fundo), fill=OURO_ESC, width=2)
    com_sombra(img).save(os.path.join(SAIDA, nome + '.png'))


def final(nome):
    bloco(nome, [('NOITES BÍBLICAS', titulo(110, 700), CREME, 40), ('---', titulo(30), OURO, 40),
                 ('Fica em paz. Até a próxima noite.', italico(66), OURO, 0)])


def comentario(nome):
    bloco(nome, [('Comente aqui embaixo:', italico(64), OURO, 30), ('QUAL PASSAGEM', titulo(96, 700), CREME, 16),
                 ('MAIS FEZ SENTIDO', titulo(96, 700), CREME, 16), ('PARA VOCÊ?', titulo(96, 700), CREME, 40),
                 ('---', titulo(30), OURO, 0)])


CAPS = ['Abraão e Melquisedeque', 'O dízimo não era dinheiro', 'A herança dos levitas', 'Malaquias e a casa do tesouro',
        'Jesus era da tribo errada', 'O imposto do templo', 'Os fariseus e a hortelã', 'Deus ama quem dá com alegria']

VERSOS = [
    ('v_gn14_20', 'E Abrão deu-lhe o dízimo de tudo.', 'Gênesis 14:20'),
    ('v_gn28_22', 'E, de tudo quanto me deres, certamente te darei o dízimo.', 'Gênesis 28:22'),
    ('v_nm18_21', 'E eis que aos filhos de Levi tenho dado todos os dízimos em Israel por herança, pelo ministério que executam.', 'Números 18:21'),
    ('v_dt14_28', 'Ao fim de três anos, tirarás todos os dízimos... Então virá o levita, e o estrangeiro, e o órfão, e a viúva, que estão dentro das tuas portas, e comerão, e fartar-se-ão.', 'Deuteronômio 14:28-29'),
    ('v_ml3_10', 'Trazei todos os dízimos à casa do tesouro, para que haja mantimento na minha casa, e depois fazei prova de mim, diz o Senhor dos Exércitos, se eu não vos abrir as janelas do céu.', 'Malaquias 3:10'),
    ('v_hb7_14', 'Visto ser manifesto que nosso Senhor procedeu de Judá, e concernente a essa tribo nunca Moisés falou de sacerdócio.', 'Hebreus 7:14'),
    ('v_lc8_3', 'E Joana, mulher de Cuza, procurador de Herodes, e Suzana, e muitas outras que o serviam com seus bens.', 'Lucas 8:3'),
    ('v_mt23_23', 'Ai de vós, escribas e fariseus, hipócritas! Pois que dizimais a hortelã, o endro e o cominho e desprezais o mais importante da lei: o juízo, a misericórdia e a fé.', 'Mateus 23:23'),
    ('deveis', 'Deveis, porém, fazer essas coisas e não omitir aquelas.', 'Mateus 23:23'),
    ('v_lc18_12', 'Jejuo duas vezes na semana e dou os dízimos de tudo quanto possuo.', 'Lucas 18:12'),
    ('v_2co9_7', 'Cada um contribua segundo propôs no seu coração, não com tristeza ou por necessidade; porque Deus ama ao que dá com alegria.', '2 Coríntios 9:7'),
    ('v_1co16_2', 'No primeiro dia da semana, cada um de vós ponha de parte o que puder ajuntar, conforme a sua prosperidade.', '1 Coríntios 16:2'),
]

if __name__ == '__main__':
    os.makedirs(SAIDA, exist_ok=True)
    abertura('abertura')
    for v in VERSOS:
        versiculo(*v)
    for i, c in enumerate(CAPS, 1):
        capitulo(f'cap{i}', i, c)
    colunas('evangelhos', [('MATEUS', ''), ('MARCOS', ''), ('LUCAS', ''), ('JOÃO', '')],
            'NENHUMA COBRANÇA DE DÍZIMO EM')
    bloco('nao_dinheiro', [('O DÍZIMO', titulo(120, 800), CREME, 10), ('NÃO ERA DINHEIRO', titulo(120, 800), OURO, 40),
                           ('---', titulo(30), OURO, 30), ('cereal · vinho · azeite · frutos · gado', italico(60), CREME, 0)])
    bloco('juda', [('TRIBO DE JUDÁ', titulo(120, 800), OURO, 40), ('---', titulo(30), OURO, 30),
                   ('O dízimo pertencia, por lei, à tribo de Levi', italico(62), CREME, 0)])
    colunas('tres_coisas', [('DÍZIMO', 'para os levitas · Nm 18'), ('IMPOSTO\nDO TEMPLO', 'duas dracmas · Êx 30'),
                            ('OFERTA\nVOLUNTÁRIA', 'do coração · Lc 8')], 'TRÊS COISAS DIFERENTES')
    for i, (a, b) in enumerate([('NASCEU NA TRIBO DE JUDÁ', 'e o dízimo era dos levitas'),
                                ('VIVEU DE GENEROSIDADE', 'ninguém era cobrado'),
                                ('DEUS OLHA O CORAÇÃO', 'não as folhas de hortelã')], 1):
        bloco(f'porque{i}', [(f'{i}', titulo(130, 800), OURO, 20), (a, titulo(92, 700), CREME, 30),
                             ('---', titulo(30), OURO, 30), (b, italico(60), OURO, 0)])
    comentario('comentario')
    final('final')
    print('ok')
