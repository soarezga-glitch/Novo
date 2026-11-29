"""Biblioteca de desenhos em traço grosso + cor forte (contraste alto sobre papel cor de areia).

Cada ícone é um <g> centrado em (0,0), cabendo em ~240x240.
Traços: class="tinta" (desenhados com efeito de mão). data-cor = cor de preenchimento que entra depois do traço.
"""
# paleta forte (nada de amarelo claro nem branco sobre o papel)
R, N, G, O, P, S, B, T = '#b3261e', '#1f4e8c', '#2e6b30', '#c25a12', '#6b2d6b', '#7d776d', '#7a4a22', '#1d6f73'
OC = '#a8670a'   # ocre escuro (trigo, moedas)
CLARO = '#fff1d6'  # só para texto sobre fundo escuro de um ícone


def t(d, cor=None, cls='', extra=''):
    c = f' data-cor="{cor}"' if cor else ''
    return f'<path class="tinta {cls}"{c} d="{d}" {extra}/>'


def circ(cx, cy, r, cor=None, cls=''):
    c = f' data-cor="{cor}"' if cor else ''
    return f'<circle class="tinta {cls}"{c} cx="{cx}" cy="{cy}" r="{r}"/>'


def txt(x, y, s, tam=46, cor=CLARO):
    return f'<text class="rotin" x="{x}" y="{y}" text-anchor="middle" style="font-size:{tam}px;fill:{cor}">{s}</text>'


def livro(cor=R):
    return t('M-60 -85 L60 -85 L60 85 L-60 85 Z', cor) + t('M-46 -85 L-46 85') + \
        t('M-14 -40 L46 -40 M-14 -14 L34 -14', cls='fina') + t('M-2 25 L32 25 M15 8 L15 60', cls='fina')


def x_vermelho():
    return t('M-75 -75 L75 75 M75 -75 L-75 75', cls='verm')


def pergaminho(cor='#c97b3a'):
    return t('M-110 -70 Q-110 -95 -85 -95 L95 -95 Q120 -95 120 -70 Q120 -45 95 -45 L85 -45 L85 80 Q85 100 60 100 '
             'L-110 100 Q-135 100 -135 75 Q-135 50 -110 50 Z', cor) + \
        t('M-90 -20 L60 -20 M-90 12 L45 12 M-90 44 L55 44', cls='fina')


def lupa():
    return circ(-15, -15, 70, '#4f9aa8') + t('M38 38 L105 105', extra='style="stroke-width:26;stroke:#5a3210"')


def interrogacao():
    return t('M-55 -60 Q-55 -120 5 -120 Q65 -120 65 -62 Q65 -20 20 0 Q5 8 5 40 L5 60', cls='verm', extra='style="stroke-width:26"') + \
        '<circle class="preench" cx="5" cy="105" r="17" style="fill:#b3261e"/>'


def tabuas():
    return t('M-115 100 L-115 -40 Q-115 -110 -55 -110 Q5 -110 5 -40 L5 100 Z', S) + \
        t('M15 100 L15 -40 Q15 -110 75 -110 Q135 -110 135 -40 L135 100 Z', '#8d867b') + \
        t('M-90 -30 L-20 -30 M-90 5 L-20 5 M-90 40 L-25 40 M40 -30 L110 -30 M40 5 L110 5 M40 40 L105 40', cls='fina')


def cesto():
    return t('M-120 -50 L120 -50 L95 100 Q90 115 75 115 L-75 115 Q-90 115 -95 100 Z', O) + \
        t('M-110 0 L110 0 M-102 50 L102 50 M-60 -50 L-48 115 M0 -50 L0 115 M60 -50 L48 115', cls='fina') + \
        t('M-120 -50 Q0 -150 120 -50')


def biblia():
    return t('M0 -50 Q-140 -110 -250 -70 L-250 110 Q-140 70 0 130 Q140 70 250 110 L250 -70 Q140 -110 0 -50 Z', '#d08a3c') + \
        t('M0 -50 L0 130') + \
        t('M-210 -30 Q-110 -60 -30 -20 M-210 10 Q-110 -20 -30 20 M-210 50 Q-110 20 -30 60 M30 -20 Q110 -60 210 -30 '
          'M30 20 Q110 -20 210 10 M30 60 Q110 20 210 50', cls='fina') + \
        t('M0 -95 L0 -170 M-90 -90 L-150 -150 M90 -90 L150 -150', cls='raio')


def espada():
    return t('M-12 70 L-12 -95 L0 -125 L12 -95 L12 70 Z', S) + t('M-55 70 L55 70', extra='style="stroke-width:16"') + \
        t('M0 75 L0 120', extra='style="stroke-width:16;stroke:#5a3210"') + circ(0, 128, 12, B)


def coroa(cor=O):
    return t('M-110 60 L-110 -40 L-60 10 L0 -70 L60 10 L110 -40 L110 60 Z', cor) + t('M-110 85 L110 85', extra='style="stroke-width:16"') + \
        circ(0, -82, 14, R) + circ(-110, -52, 11, R) + circ(110, -52, 11, R)


def calice():
    return t('M-75 -90 L75 -90 Q75 0 0 10 Q-75 0 -75 -90 Z', R) + t('M0 10 L0 85') + t('M-55 100 Q0 70 55 100 Z', OC)


def dez(cor=G, texto='10%'):
    return circ(0, 0, 105, cor) + txt(0, 26, texto, 78)


def coracao(cor=R):
    return t('M0 95 Q-130 10 -110 -55 Q-90 -115 -30 -100 Q0 -90 0 -55 Q0 -90 30 -100 Q90 -115 110 -55 Q130 10 0 95 Z', cor)


def escada():
    return t('M-55 120 L-35 -120 M55 120 L35 -120', extra='style="stroke:#5a3210;stroke-width:14"') + \
        t('M-51 80 L51 80 M-47 35 L47 35 M-43 -10 L43 -10 M-39 -55 L39 -55 M-36 -95 L36 -95', cls='fina') + \
        t('M60 -120 L95 -150 M100 -110 L140 -120', cls='raio')


def tenda(cor=B):
    return t('M-130 95 L0 -105 L130 95 Z', cor) + t('M-30 95 L0 20 L30 95') + t('M0 -105 L0 -135 L40 -122 L0 -110', cls='fina')


def cidade():
    return t('M-130 100 L-130 -30 L-100 -30 L-100 -60 L-70 -60 L-70 -30 L-30 -30 L-30 -90 L30 -90 L30 -30 L70 -30 L70 -60 '
             'L100 -60 L100 -30 L130 -30 L130 100 Z', S) + t('M-25 100 L-25 40 Q0 15 25 40 L25 100', cls='fina') + \
        t('M-90 10 L-70 10 M70 10 L90 10', cls='fina')


def trigo():
    s = t('M0 125 L0 -60', extra='style="stroke:#5a3210"')
    for y in (-110, -70, -30, 10):
        s += t(f'M0 {y + 30} Q-45 {y + 10} -40 {y - 20} Q-5 {y - 5} 0 {y + 30} Z', OC)
        s += t(f'M0 {y + 30} Q45 {y + 10} 40 {y - 20} Q5 {y - 5} 0 {y + 30} Z', OC)
    return s + t('M0 -95 Q-18 -130 0 -150 Q18 -130 0 -95 Z', OC)


def uva():
    s = t('M0 -95 L0 -125 Q30 -140 55 -120', extra='style="stroke:#5a3210"') + t('M5 -110 Q60 -150 90 -100 Q45 -85 5 -110 Z', G)
    for cx, cy in [(-40, -60), (0, -60), (40, -60), (-20, -20), (20, -20), (-40, 20), (0, 20), (40, 20), (-20, 58), (20, 58), (0, 95)]:
        s += circ(cx, cy, 24, P)
    return s


def jarro():
    return t('M-30 -110 L30 -110 L22 -80 Q85 -50 80 20 Q75 95 0 110 Q-75 95 -80 20 Q-85 -50 -22 -80 Z', O) + \
        t('M-22 -80 Q-70 -95 -62 -35 M22 -80 Q70 -95 62 -35', cls='fina') + t('M-55 20 Q0 40 55 20', cls='fina')


def roma():
    return circ(0, 15, 90, R) + t('M-25 -75 L-15 -100 L0 -80 L15 -100 L25 -75', cls='fina')


def ovelha():
    s = ''
    for cx, cy in [(-55, -15), (-15, -40), (30, -35), (60, 0), (30, 35), (-20, 40), (-60, 25)]:
        s += circ(cx, cy, 42, '#a59c8e')
    return s + t('M60 -25 Q115 -40 120 10 Q115 45 75 35 Z', '#3a2a1c') + t('M-50 70 L-50 115 M-10 75 L-10 120 M25 75 L25 120 M55 65 L55 110')


def moeda(cor=OC, letra='$'):
    return circ(0, 0, 95, cor) + circ(0, 0, 68, None, 'fina') + txt(0, 28, letra, 80)


def nota():
    return t('M-140 -70 L140 -70 L140 70 L-140 70 Z', G) + circ(0, 0, 40, None, 'fina') + t('M-115 -45 L-80 -45 M80 45 L115 45', cls='fina')


def mapa12():
    s = ''
    cores = [R, N, G, O, P, T, B, S, R, N, G, O]
    k = 0
    for i in range(3):
        for j in range(4):
            x, y = -150 + j * 100, -110 + i * 80
            if (i, j) == (1, 1):
                s += f'<rect class="tinta tracejado" x="{x - 40}" y="{y - 30}" width="80" height="60" rx="10"/>'
                s += txt(x, y + 14, 'Levi', 34, '#b3261e')
            else:
                s += f'<rect class="tinta fina" data-cor="{cores[k]}" x="{x - 40}" y="{y - 30}" width="80" height="60" rx="10"/>'
            k += 1
    return s


def tabernaculo():
    return t('M-140 100 L-140 0 L140 0 L140 100 Z', '#a59c8e') + t('M-30 100 L-30 -70 L60 -70 L60 100 Z', N) + \
        t('M-50 -70 L15 -125 L80 -70 Z', R) + t('M-110 30 L-60 30 L-60 100', cls='fina')


def pessoa(cor=N, veu=False, cajado=False, pequeno=False, chapeu=False):
    k = 0.75 if pequeno else 1.0
    s = f'<g transform="scale({k}) translate(0 {30 if pequeno else 0})">'
    if veu:
        s += t('M-58 -50 Q-58 -128 0 -128 Q58 -128 58 -50 L66 20 L-66 20 Z', cor)
    s += circ(0, -72, 36, '#c48a5c') + t('M-70 110 L-45 -25 Q0 -45 45 -25 L70 110 Z', cor)
    if chapeu:
        s += t('M-40 -105 L0 -150 L40 -105 Z', cor)
    if cajado:
        s += t('M90 120 L90 -80 Q90 -115 60 -110', extra='style="stroke:#5a3210;stroke-width:12"')
    return s + '</g>'


def escudo():
    return t('M0 -120 L105 -80 Q105 50 0 120 Q-105 50 -105 -80 Z', N) + t('M0 -70 L0 70 M-55 -10 L55 -10', extra='style="stroke:#fff1d6;stroke-width:16"')


def celeiro(vazio=True):
    s = t('M-130 110 L-130 -20 L0 -115 L130 -20 L130 110 Z', R) + t('M-50 110 L-50 10 L50 10 L50 110 Z', '#3a2a1c')
    if vazio:
        s += t('M-50 10 L50 110 M50 10 L-50 110', cls='fina', extra='style="stroke:#e9d5ae"')
    return s


def nuvem():
    return t('M-110 20 Q-140 -30 -90 -50 Q-80 -110 -10 -95 Q40 -140 90 -80 Q145 -75 125 -15 Q140 30 90 30 L-90 30 Q-115 30 -110 20 Z', N) + \
        t('M-70 60 L-85 105 M-20 60 L-35 105 M30 60 L15 105 M80 60 L65 105', extra='style="stroke:#1f4e8c;stroke-width:12"')


def corrente():
    return t('M-140 -20 Q-140 -55 -105 -55 L-35 -55 Q0 -55 0 -20 Q0 15 -35 15 L-105 15 Q-140 15 -140 -20 Z', S) + \
        t('M20 0 Q20 -35 55 -35 L105 -35 Q140 -35 140 0 Q140 35 105 35 L55 35 Q20 35 20 0', S) + \
        t('M5 -60 L30 -90 M10 40 L40 70', cls='verm', extra='style="stroke-width:10"')


def bolsa():
    return t('M-70 -60 Q-120 40 -80 100 Q0 130 80 100 Q120 40 70 -60 Z', B) + t('M-70 -60 Q0 -40 70 -60') + \
        t('M-40 -75 Q0 -130 40 -75', cls='fina') + txt(0, 65, '$', 70)


def duas_moedas():
    return '<g transform="translate(-65 0) scale(0.75)">' + moeda(OC, '2') + '</g><g transform="translate(70 10) scale(0.75)">' + moeda(OC, '2') + '</g>'


def hortela():
    s = t('M0 125 L0 -80', extra='style="stroke:#1f4a1f"')
    for y, lado in [(-90, 1), (-40, -1), (0, 1), (45, -1)]:
        s += t(f'M0 {y + 20} Q{lado * 90} {y - 10} {lado * 95} {y - 60} Q{lado * 30} {y - 55} 0 {y + 20} Z', G)
    return s


def cominho():
    s = ''
    for cx, cy, a in [(-60, -40, 20), (0, -60, -15), (55, -30, 35), (-35, 20, -30), (25, 25, 10), (-70, 75, 5), (10, 85, -25), (70, 60, 25)]:
        s += f'<ellipse class="tinta fina" data-cor="{B}" cx="{cx}" cy="{cy}" rx="34" ry="15" transform="rotate({a} {cx} {cy})"/>'
    return s


def balanca():
    return t('M0 -110 L0 110 M-60 110 L60 110', extra='style="stroke-width:14"') + t('M-120 -70 L120 -70', extra='style="stroke-width:12"') + \
        t('M-120 -70 L-160 20 M-120 -70 L-80 20 M120 -70 L80 20 M120 -70 L160 20', cls='fina') + \
        t('M-170 20 Q-120 70 -70 20 Z', O) + t('M70 20 Q120 70 170 20 Z', O)


def trofeu():
    return t('M-70 -100 L70 -100 Q70 10 0 25 Q-70 10 -70 -100 Z', OC) + \
        t('M-70 -80 Q-125 -75 -110 -30 Q-95 0 -60 -15 M70 -80 Q125 -75 110 -30 Q95 0 60 -15') + \
        t('M0 25 L0 70') + t('M-60 70 L60 70 L60 110 L-60 110 Z', B)


def chama():
    return t('M0 120 Q-95 90 -80 10 Q-70 -50 -20 -80 Q-30 -30 5 -20 Q0 -90 50 -130 Q45 -60 85 -20 Q115 30 85 80 Q60 115 0 120 Z', O) + \
        t('M0 110 Q-45 85 -30 35 Q-15 5 5 0 Q20 30 40 40 Q55 75 30 100 Q20 110 0 110 Z', R)


def cruz():
    return t('M-22 -130 L22 -130 L22 -60 L85 -60 L85 -20 L22 -20 L22 125 L-22 125 L-22 -20 L-85 -20 L-85 -60 L-22 -60 Z', B)


def presente():
    return t('M-100 -20 L100 -20 L100 110 L-100 110 Z', R) + t('M-115 -60 L115 -60 L115 -20 L-115 -20 Z', '#8e1c15') + \
        t('M0 -60 L0 110', extra='style="stroke:#2e6b30;stroke-width:20"') + t('M0 -60 Q-70 -130 -60 -70 M0 -60 Q70 -130 60 -70', extra='style="stroke:#2e6b30;stroke-width:14"')


def pao():
    return t('M-140 40 Q-140 -60 0 -70 Q140 -60 140 40 Q140 70 100 70 L-100 70 Q-140 70 -140 40 Z', OC) + \
        t('M-80 -30 L-60 10 M-20 -40 L0 0 M40 -35 L60 5', cls='fina')


def calendario(texto='1º'):
    return t('M-110 -90 L110 -90 L110 110 L-110 110 Z', '#a59c8e') + t('M-110 -90 L110 -90 L110 -35 L-110 -35 Z', R) + \
        t('M-60 -115 L-60 -70 M60 -115 L60 -70', extra='style="stroke-width:14"') + txt(0, 75, texto, 90, '#120a03')


def cadeado():
    return t('M-60 -20 L-60 -70 Q-60 -125 0 -125 Q60 -125 60 -70 L60 -20', extra='style="stroke-width:20"') + \
        t('M-100 -20 L100 -20 L100 110 L-100 110 Z', S) + circ(0, 30, 16, '#120a03') + t('M0 40 L0 75', extra='style="stroke-width:12"')


def barraca():
    return t('M-130 -60 L130 -60 L110 -110 L-110 -110 Z', R) + t('M-120 -60 L-120 110 M120 -60 L120 110') + \
        t('M-130 40 L130 40 L130 110 L-130 110 Z', B) + t('M-65 -110 L-75 -60 M0 -110 L0 -60 M65 -110 L75 -60', extra='style="stroke:#fff1d6;stroke-width:10"') + \
        circ(-60, 15, 22, OC) + circ(0, 15, 22, OC) + circ(60, 15, 22, OC)


def balao():
    return t('M-140 -90 L140 -90 Q160 -90 160 -70 L160 40 Q160 60 140 60 L-30 60 L-90 120 L-80 60 L-140 60 Q-160 60 -160 40 '
             'L-160 -70 Q-160 -90 -140 -90 Z', N) + circ(-60, -15, 14, '#fff1d6') + circ(0, -15, 14, '#fff1d6') + circ(60, -15, 14, '#fff1d6')


ICONES = {
    'livro': livro, 'x': x_vermelho, 'pergaminho': pergaminho, 'lupa': lupa, 'interrogacao': interrogacao,
    'tabuas': tabuas, 'cesto': cesto, 'biblia': biblia, 'espada': espada, 'coroa': coroa, 'calice': calice,
    'dez': dez, 'coracao': coracao, 'escada': escada, 'tenda': tenda, 'cidade': cidade, 'trigo': trigo,
    'uva': uva, 'jarro': jarro, 'roma': roma, 'ovelha': ovelha, 'moeda': moeda, 'nota': nota, 'mapa12': mapa12,
    'tabernaculo': tabernaculo, 'pessoa': pessoa, 'escudo': escudo, 'celeiro': celeiro, 'nuvem': nuvem,
    'corrente': corrente, 'bolsa': bolsa, 'duas_moedas': duas_moedas, 'hortela': hortela, 'cominho': cominho,
    'balanca': balanca, 'trofeu': trofeu, 'chama': chama, 'cruz': cruz, 'presente': presente, 'pao': pao,
    'calendario': calendario, 'cadeado': cadeado, 'barraca': barraca, 'balao': balao,
}
