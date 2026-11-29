"""Ilustrações detalhadas (Israel antigo) para os vídeos no estilo papel.

Método das skills do projeto "objetos-detalhados" e "cenario-ilustrado":
uma luz só (vem da ESQUERDA), 3 a 4 tons por volume + brilho, textura com variação,
sinais de uso, contorno escuro (#1D1D2B), sombra de contato no chão.
Nada realista, mas com proporção e detalhe de ilustração de livro.

Objetos: função(s=1) -> SVG centrado no meio da BASE (0,0 = chão), cabendo em ~ 300 x 300 * s.
Ambientes: função() -> SVG 1920 x 1080 completo.
"""
import math, random

TINTA = '#1D1D2B'
_n = [0]


def uid(p):
    _n[0] += 1
    return f'{p}{_n[0]}'


def _rgb(c):
    c = c.lstrip('#'); return [int(c[i:i + 2], 16) for i in (0, 2, 4)]


def tom(c, k):
    """k>0 clareia (mistura com branco), k<0 escurece"""
    r = _rgb(c)
    r = [v + (255 - v) * k if k > 0 else v * (1 + k) for v in r]
    return '#%02x%02x%02x' % tuple(max(0, min(255, round(v))) for v in r)


def mix(a, b, u):
    A, B = _rgb(a), _rgb(b)
    return '#%02x%02x%02x' % tuple(round(A[i] + (B[i] - A[i]) * u) for i in range(3))


def lin(id_, cores, x1=0, y1=0, x2=1, y2=0):
    st = ''.join(f'<stop offset="{o}" stop-color="{c}"' + (f' stop-opacity="{aa[0]}"' if aa else '') + '/>' for o, c, *aa in cores)
    return f'<linearGradient id="{id_}" x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}">{st}</linearGradient>'


def rad(id_, cores, cx=0.4, cy=0.35, r=0.75):
    st = ''.join(f'<stop offset="{o}" stop-color="{c}"' + (f' stop-opacity="{a}"' if a is not None else '') + '/>'
                 for o, c, *aa in cores for a in [aa[0] if aa else None])
    return f'<radialGradient id="{id_}" cx="{cx}" cy="{cy}" r="{r}">{st}</radialGradient>'


def contato(w, y=0, op=0.38):
    i = uid('sc')
    return (f'<defs>{rad(i, [(0, "#000", op), (1, "#000", 0)], 0.5, 0.5, 0.5)}</defs>'
            f'<ellipse cx="{w * 0.08}" cy="{y}" rx="{w * 0.62}" ry="{w * 0.11}" fill="url(#{i})"/>')


def g(s, conteudo):
    return f'<g transform="scale({s})">{conteudo}</g>'


# ================================================================ OBJETOS
def tamborim(s=1.0, seed=1):
    rnd = random.Random(seed)
    a, b, c = uid('tb'), uid('tb'), uid('tb')
    d = f'<defs>{lin(a, [(0, "#c98a4b"), (0.45, "#a0612c"), (1, "#5e3316")], 0, 0, 1, 1)}' \
        f'{rad(b, [(0, "#f6e2b6"), (0.6, "#e3c38a"), (1, "#b98d52")], 0.38, 0.32, 0.8)}' \
        f'{lin(c, [(0, "#f4f4f4"), (0.5, "#b9bcc2"), (1, "#6d7078")], 0, 0, 1, 1)}</defs>'
    cy = -150
    s_ = contato(260, 0)
    # fitas penduradas atrás
    for k, (cor, dx) in enumerate([('#b3261e', -40), ('#1f4e8c', -5), ('#2e6b30', 28)]):
        s_ += f'<path d="M{dx} {cy + 95} q{-14 + k * 6} 40 {6 + k * 4} 80 q12 30 -4 60" stroke="{TINTA}" stroke-width="15" fill="none" stroke-linecap="round"/>' \
              f'<path d="M{dx} {cy + 95} q{-14 + k * 6} 40 {6 + k * 4} 80 q12 30 -4 60" stroke="{cor}" stroke-width="9" fill="none" stroke-linecap="round"/>'
    # aro (espessura em perspectiva)
    s_ += f'<ellipse cx="6" cy="{cy + 10}" rx="128" ry="112" fill="#5e3316" stroke="{TINTA}" stroke-width="6"/>'
    s_ += f'<ellipse cx="0" cy="{cy}" rx="128" ry="112" fill="url(#{a})" stroke="{TINTA}" stroke-width="6"/>'
    # couro
    s_ += f'<ellipse cx="0" cy="{cy}" rx="98" ry="84" fill="url(#{b})" stroke="{TINTA}" stroke-width="4"/>'
    for _ in range(26):
        x, y = rnd.uniform(-75, 75), rnd.uniform(-60, 60)
        if (x / 80) ** 2 + (y / 66) ** 2 < 1:
            s_ += f'<circle cx="{x:.1f}" cy="{cy + y:.1f}" r="{rnd.uniform(1.5, 4):.1f}" fill="#9b6f3a" opacity="{rnd.uniform(.15, .35):.2f}"/>'
    s_ += f'<path d="M-60 {cy - 40} q30 -25 70 -18" stroke="#fff" stroke-width="7" opacity=".45" fill="none" stroke-linecap="round"/>'
    # costura do couro
    for k in range(24):
        ang = k / 24 * 2 * math.pi
        s_ += f'<circle cx="{103 * math.cos(ang):.1f}" cy="{cy + 89 * math.sin(ang):.1f}" r="3" fill="#4a2a12"/>'
    # platinelas de metal nas fendas do aro
    for ang in (200, 250, 300, 340, 20, 140):
        r_ = math.radians(ang); x, y = 116 * math.cos(r_), cy + 100 * math.sin(r_)
        s_ += f'<rect x="{x - 15:.1f}" y="{y - 9:.1f}" width="30" height="18" rx="4" fill="#2a160a" transform="rotate({ang + 90} {x:.1f} {y:.1f})"/>'
        s_ += f'<ellipse cx="{x:.1f}" cy="{y:.1f}" rx="12" ry="7" fill="url(#{c})" stroke="{TINTA}" stroke-width="2.5" transform="rotate({ang + 90} {x:.1f} {y:.1f})"/>'
    # desgaste no aro
    for _ in range(10):
        ang = rnd.uniform(0, 2 * math.pi)
        s_ += f'<path d="M{118 * math.cos(ang):.1f} {cy + 102 * math.sin(ang):.1f} l{rnd.uniform(-8, 8):.1f} {rnd.uniform(-4, 4):.1f}" stroke="#3b1f0c" stroke-width="2" opacity=".6"/>'
    s_ += f'<path d="M-110 {cy - 50} q-10 40 6 90" stroke="#f3c98e" stroke-width="6" opacity=".5" fill="none" stroke-linecap="round"/>'
    return g(s, d + s_)


def espada(s=1.0):
    a, b, c = uid('es'), uid('es'), uid('es')
    d = f'<defs>{lin(a, [(0, "#f2f2ee"), (0.48, "#c9c8c0"), (0.52, "#8f8e88"), (1, "#5d5c58")])}' \
        f'{lin(b, [(0, "#f0c46a"), (0.5, "#b8862c"), (1, "#6b4a12")], 0, 0, 0, 1)}' \
        f'{lin(c, [(0, "#8a5a33"), (1, "#3b2210")])}</defs>'
    s_ = contato(200, 0)
    # lâmina (vertical, ponta para cima)
    s_ += f'<path d="M-22 -110 L-18 -380 L0 -430 L18 -380 L22 -110 Z" fill="url(#{a})" stroke="{TINTA}" stroke-width="5"/>'
    s_ += f'<path d="M0 -405 L0 -125" stroke="#6f6e68" stroke-width="5"/><path d="M-4 -400 L-4 -130" stroke="#fff" stroke-width="2" opacity=".7"/>'
    s_ += '<path d="M-14 -340 l6 -30 M10 -260 l5 -22 M-12 -190 l4 -18" stroke="#fff" stroke-width="3" opacity=".55"/>'
    s_ += '<path d="M8 -300 l7 4 M-6 -220 l-6 5" stroke="#4a4944" stroke-width="2"/>'   # pequenos cortes de uso
    # guarda de bronze com rebites
    s_ += f'<path d="M-70 -118 Q0 -140 70 -118 L66 -96 Q0 -112 -66 -96 Z" fill="url(#{b})" stroke="{TINTA}" stroke-width="5"/>'
    for x in (-48, 0, 48):
        s_ += f'<circle cx="{x}" cy="{-110 + abs(x) * 0.08}" r="5" fill="#f6d98a" stroke="{TINTA}" stroke-width="2"/>'
    # cabo de couro enrolado
    s_ += f'<rect x="-15" y="-98" width="30" height="78" rx="6" fill="url(#{c})" stroke="{TINTA}" stroke-width="5"/>'
    for y in range(-92, -24, 11):
        s_ += f'<path d="M-15 {y} L15 {y + 8}" stroke="#2a1708" stroke-width="3"/>'
    # pomo
    s_ += f'<circle cx="0" cy="-8" r="19" fill="url(#{b})" stroke="{TINTA}" stroke-width="5"/><circle cx="-6" cy="-14" r="5" fill="#fff" opacity=".6"/>'
    return g(s, d + s_)


def lamparina(s=1.0, chama=True):
    a, b, c = uid('lp'), uid('lp'), uid('lp')
    d = f'<defs>{rad(a, [(0, "#e0915a"), (0.55, "#b0582a"), (1, "#6a2e12")], 0.35, 0.3, 0.85)}' \
        f'{rad(b, [(0, "#fff7c2"), (0.35, "#ffc23d"), (0.75, "#ff6a10"), (1, "#ff3d00", 0)], 0.5, 0.65, 0.6)}' \
        f'{rad(c, [(0, "#ffcf5a", .55), (1, "#ffcf5a", 0)], 0.5, 0.5, 0.5)}</defs>'
    s_ = contato(280, 0)
    if chama:
        s_ += f'<circle cx="120" cy="-150" r="170" fill="url(#{c})"/>'
    # corpo (vista 3/4)
    s_ += f'<path d="M-150 -40 Q-160 -105 -60 -118 Q40 -128 110 -92 L165 -88 Q182 -82 168 -66 L120 -40 Q60 -6 -40 -8 Q-140 -10 -150 -40 Z" fill="url(#{a})" stroke="{TINTA}" stroke-width="6"/>'
    s_ += f'<ellipse cx="-30" cy="-92" rx="58" ry="20" fill="#3a1a08" stroke="{TINTA}" stroke-width="4"/>'
    s_ += '<path d="M-70 -96 q30 -8 60 -4" stroke="#d9a05b" stroke-width="4" opacity=".6" fill="none"/>'   # brilho do azeite
    s_ += f'<ellipse cx="-30" cy="-92" rx="78" ry="30" fill="none" stroke="{tom("#b0582a", -0.3)}" stroke-width="5"/>'
    for k in range(9):
        s_ += f'<circle cx="{-110 + k * 22}" cy="{-58 + (k % 2) * 4}" r="4.5" fill="#6a2e12"/>'
    s_ += f'<path d="M-150 -60 Q-200 -70 -190 -40 Q-180 -20 -148 -32" fill="none" stroke="{TINTA}" stroke-width="9"/>'   # alça
    s_ += '<path d="M-120 -96 q20 -14 60 -16" stroke="#fff" stroke-width="7" opacity=".35" fill="none" stroke-linecap="round"/>'
    s_ += '<path d="M60 -40 q30 -6 52 -24" stroke="#000" stroke-width="10" opacity=".18" fill="none"/>'
    s_ += f'<path d="M150 -92 L160 -108" stroke="{TINTA}" stroke-width="7"/>'   # pavio
    if chama:
        s_ += f'<path class="chama" d="M158 -100 Q120 -150 150 -210 Q160 -175 175 -170 Q170 -215 195 -250 Q205 -180 200 -140 Q195 -105 158 -100 Z" fill="url(#{b})"/>'
    return g(s, d + s_)


def pergaminho(s=1.0, selo=True, seed=3):
    rnd = random.Random(seed)
    a, b = uid('pg'), uid('pg')
    d = f'<defs>{lin(a, [(0, "#f1d9a6"), (0.6, "#e2c088"), (1, "#c49a5c")], 0, 0, 1, 1)}' \
        f'{lin(b, [(0, "#a8723f"), (0.4, "#7a4a22"), (1, "#3e220d")], 0, 0, 1, 0)}</defs>'
    s_ = contato(330, 0)
    s_ += f'<path d="M-140 -250 Q-150 -150 -138 -40 L150 -30 Q140 -140 150 -240 Z" fill="url(#{a})" stroke="{TINTA}" stroke-width="5"/>'
    for _ in range(18):
        x, y = rnd.uniform(-120, 130), rnd.uniform(-230, -50)
        s_ += f'<ellipse cx="{x:.0f}" cy="{y:.0f}" rx="{rnd.uniform(6, 22):.0f}" ry="{rnd.uniform(4, 12):.0f}" fill="#b98a4e" opacity="{rnd.uniform(.08, .2):.2f}"/>'
    for k, y in enumerate(range(-215, -60, 20)):
        x0 = -110 + rnd.uniform(0, 12); x1 = 115 - rnd.uniform(0, 40)
        pts = ' '.join(f'{x:.0f},{y + math.sin(x / 9 + k) * 2.5:.1f}' for x in range(int(x0), int(x1), 6))
        s_ += f'<polyline points="{pts}" fill="none" stroke="#3a2412" stroke-width="3.2" stroke-dasharray="{rnd.randint(8, 18)} 5"/>'
    for y0 in (-262, -42):
        s_ += f'<rect x="-168" y="{y0}" width="336" height="34" rx="17" fill="url(#{b})" stroke="{TINTA}" stroke-width="5"/>'
        s_ += f'<path d="M-150 {y0 + 9} H150" stroke="#c89560" stroke-width="4" opacity=".6"/>'
        for x in (-182, 182):
            s_ += f'<circle cx="{x}" cy="{y0 + 17}" r="16" fill="#5e3316" stroke="{TINTA}" stroke-width="5"/><circle cx="{x - 4}" cy="{y0 + 12}" r="4" fill="#d9a05b" opacity=".7"/>'
    if selo:
        s_ += f'<path d="M95 -70 q22 -24 46 0 q10 26 -12 40 q-30 8 -40 -14 q-6 -12 6 -26z" fill="#9e1b14" stroke="{TINTA}" stroke-width="4"/>' \
              '<circle cx="118" cy="-55" r="12" fill="none" stroke="#5e0e0a" stroke-width="3"/><path d="M104 -66 q6 -6 14 -6" stroke="#fff" stroke-width="3" opacity=".5"/>'
    return g(s, d + s_)


def altar(s=1.0, fogo=True, seed=5):
    rnd = random.Random(seed)
    s_ = contato(340, 0, 0.45)
    a, b = uid('al'), uid('al')
    d = f'<defs>{rad(a, [(0, "#fff3b0"), (0.3, "#ffc23d"), (0.7, "#ff6a10"), (1, "#c8240a")], 0.5, 0.8, 0.8)}' \
        f'{rad(b, [(0, "#ffb347", .5), (1, "#ffb347", 0)], 0.5, 0.5, 0.5)}</defs>'
    if fogo:
        s_ += f'<circle cx="0" cy="-260" r="230" fill="url(#{b})"/>'
    base = '#8d857a'
    rows = [(-170, 0, 5), (-150, -62, 4), (-135, -122, 4)]
    for x0, y0, n in rows:
        w = -2 * x0 / n
        for k in range(n):
            x = x0 + k * w; h = 60 + rnd.uniform(-6, 4); c = tom(base, rnd.uniform(-0.12, 0.12))
            s_ += f'<path d="M{x + 4:.0f} {y0:.0f} q-6 {-h / 2:.0f} 2 {-h:.0f} q{w / 2:.0f} -6 {w - 8:.0f} 0 q6 {h / 2:.0f} 0 {h:.0f} z" fill="{c}" stroke="{TINTA}" stroke-width="4.5"/>'
            s_ += f'<path d="M{x + 10:.0f} {y0 - h + 10:.0f} q{w / 3:.0f} -4 {w / 2:.0f} 0" stroke="{tom(c, 0.35)}" stroke-width="5" fill="none" opacity=".8"/>'
            s_ += f'<path d="M{x + w - 12:.0f} {y0 - h + 12:.0f} q4 {h / 2:.0f} -2 {h - 16:.0f}" stroke="{tom(c, -0.35)}" stroke-width="6" fill="none" opacity=".7"/>'
            if rnd.random() < 0.5:
                cx = x + rnd.uniform(15, w - 15)
                s_ += f'<path d="M{cx:.0f} {y0 - h + 14:.0f} l6 14 l-5 10 l7 12" stroke="{tom(c, -0.5)}" stroke-width="2.5" fill="none"/>'
    # lenha
    for k, (x, y, r_) in enumerate([(-90, -188, -8), (-20, -192, 5), (55, -186, -4)]):
        s_ += f'<g transform="rotate({r_} {x} {y})"><rect x="{x - 70}" y="{y - 14}" width="140" height="28" rx="13" fill="#6b3f1d" stroke="{TINTA}" stroke-width="4"/>' \
              f'<path d="M{x - 55} {y - 4} H{x + 50}" stroke="#93613a" stroke-width="3"/><circle cx="{x + 66}" cy="{y}" r="11" fill="#c08a52" stroke="{TINTA}" stroke-width="3"/></g>'
    if fogo:
        s_ += f'<path class="chama" d="M-120 -200 Q-150 -280 -90 -330 Q-90 -280 -60 -270 Q-70 -360 -10 -420 Q-10 -340 30 -320 Q40 -380 80 -400 Q70 -320 110 -280 Q150 -240 120 -200 Z" fill="url(#{a})" stroke="#8c1d06" stroke-width="3"/>'
        s_ += '<path class="chama" d="M-60 -205 Q-75 -250 -40 -280 Q-30 -250 -10 -245 Q-10 -300 25 -330 Q30 -270 55 -250 Q75 -225 60 -205 Z" fill="#fff3b0" opacity=".85"/>'
        for k in range(7):
            x = rnd.uniform(-100, 100); y = rnd.uniform(-460, -330)
            s_ += f'<circle cx="{x:.0f}" cy="{y:.0f}" r="{rnd.uniform(3, 6):.1f}" fill="#ffcf5a" opacity=".8"/>'
    return g(s, d + s_)


def idolo(s=1.0, seed=7):
    rnd = random.Random(seed)
    a, b = uid('id'), uid('id')
    d = f'<defs>{lin(a, [(0, "#e8b45a"), (0.35, "#b37a28"), (0.7, "#7a4e14"), (1, "#3f2808")])}' \
        f'{lin(b, [(0, "#9d958a"), (1, "#4f4943")])}</defs>'
    s_ = contato(260, 0)
    s_ += f'<path d="M-110 0 L-100 -60 L100 -60 L110 0 Z" fill="url(#{b})" stroke="{TINTA}" stroke-width="5"/>'
    s_ += '<path d="M-100 -40 H100" stroke="#3a3530" stroke-width="3"/>'
    s_ += f'<path d="M-62 -60 L-70 -250 Q-70 -290 -30 -300 L30 -300 Q70 -290 70 -250 L62 -60 Z" fill="url(#{a})" stroke="{TINTA}" stroke-width="5"/>'
    s_ += f'<path d="M-70 -230 Q-120 -200 -110 -140 L-80 -140 Q-84 -180 -60 -200" fill="url(#{a})" stroke="{TINTA}" stroke-width="5"/>'
    s_ += f'<path d="M70 -230 Q120 -200 110 -140 L80 -140 Q84 -180 60 -200" fill="url(#{a})" stroke="{TINTA}" stroke-width="5"/>'
    s_ += f'<path d="M-48 -300 Q-60 -380 0 -390 Q60 -380 48 -300 Z" fill="url(#{a})" stroke="{TINTA}" stroke-width="5"/>'
    s_ += f'<path d="M-40 -370 Q-90 -390 -100 -440 Q-70 -410 -38 -392 M40 -370 Q90 -390 100 -440 Q70 -410 38 -392" fill="#c48a34" stroke="{TINTA}" stroke-width="5"/>'
    s_ += f'<ellipse cx="-17" cy="-345" rx="9" ry="6" fill="#ffcf5a" stroke="{TINTA}" stroke-width="3"/><ellipse cx="17" cy="-345" rx="9" ry="6" fill="#ffcf5a" stroke="{TINTA}" stroke-width="3"/>'
    s_ += '<path d="M-14 -318 Q0 -310 14 -318" stroke="#3f2808" stroke-width="4" fill="none"/>'
    for y in range(-270, -80, 34):
        s_ += f'<path d="M-58 {y} Q0 {y + 10} 58 {y}" stroke="#5a3a0c" stroke-width="3" fill="none"/>'
    for _ in range(12):
        x, y = rnd.uniform(-55, 55), rnd.uniform(-280, -80)
        s_ += f'<circle cx="{x:.0f}" cy="{y:.0f}" r="{rnd.uniform(3, 8):.0f}" fill="#3f7a5a" opacity=".55"/>'   # pátina
    s_ += '<path d="M-50 -280 Q-56 -180 -48 -80" stroke="#fff" stroke-width="7" opacity=".35" fill="none"/>'
    return g(s, d + s_)


def coroa(s=1.0, cor='#d9a32a'):
    a = uid('cr')
    d = f'<defs>{lin(a, [(0, tom(cor, 0.5)), (0.4, cor), (1, tom(cor, -0.5))])}</defs>'
    s_ = contato(280, 0)
    s_ += f'<path d="M-130 -20 L-140 -160 L-80 -100 L-40 -190 L0 -120 L40 -190 L80 -100 L140 -160 L130 -20 Q0 6 -130 -20 Z" fill="url(#{a})" stroke="{TINTA}" stroke-width="6"/>'
    s_ += f'<path d="M-132 -56 Q0 -34 132 -56" stroke="{tom(cor, -0.55)}" stroke-width="6" fill="none"/>'
    for x, c in [(-80, '#b3261e'), (0, '#1f4e8c'), (80, '#2e6b30')]:
        s_ += f'<ellipse cx="{x}" cy="-36" rx="16" ry="12" fill="{c}" stroke="{TINTA}" stroke-width="3.5"/><circle cx="{x - 5}" cy="-40" r="4" fill="#fff" opacity=".8"/>'
    for x, y in [(-140, -160), (-40, -190), (40, -190), (140, -160)]:
        s_ += f'<circle cx="{x}" cy="{y}" r="13" fill="{tom(cor, 0.2)}" stroke="{TINTA}" stroke-width="4"/><circle cx="{x - 4}" cy="{y - 4}" r="4" fill="#fff" opacity=".8"/>'
    s_ += '<path d="M-110 -120 L-104 -40" stroke="#fff" stroke-width="7" opacity=".45" stroke-linecap="round"/>'
    return g(s, d + s_)


# ================================================================ PERSONAGENS
PELE = '#c68a5e'


def _cabeca(cx, cy, barba=None, cabelo='#2a1a10', pano=None, feminina=False, expressao='serio'):
    p = uid('pl')
    d = f'<defs>{rad(p, [(0, tom(PELE, 0.25)), (0.7, PELE), (1, tom(PELE, -0.3))], 0.4, 0.35, 0.8)}</defs>'
    s = d
    if feminina:   # cabelo longo atrás
        s += f'<path d="M{cx - 44} {cy - 10} Q{cx - 60} {cy + 90} {cx - 40} {cy + 150} L{cx + 40} {cy + 150} Q{cx + 60} {cy + 90} {cx + 44} {cy - 10} Z" fill="{cabelo}" stroke="{TINTA}" stroke-width="4"/>'
    s += f'<rect x="{cx - 14}" y="{cy + 34}" width="28" height="30" fill="{tom(PELE, -0.2)}" stroke="{TINTA}" stroke-width="4"/>'
    s += f'<ellipse cx="{cx}" cy="{cy}" rx="40" ry="48" fill="url(#{p})" stroke="{TINTA}" stroke-width="5"/>'
    s += f'<ellipse cx="{cx + 39}" cy="{cy + 2}" rx="7" ry="11" fill="{tom(PELE, -0.15)}" stroke="{TINTA}" stroke-width="3"/>'
    # olhos, sobrancelhas, nariz, boca
    for dx in (-15, 15):
        s += f'<ellipse cx="{cx + dx}" cy="{cy - 6}" rx="6" ry="4.5" fill="#fff"/><circle cx="{cx + dx + 1}" cy="{cy - 6}" r="3.3" fill="#2a1a10"/>'
        inc = 4 if expressao == 'triste' else -2
        s += f'<path d="M{cx + dx - 9} {cy - 16 + (inc if dx < 0 else 0)} L{cx + dx + 9} {cy - 16 + (0 if dx < 0 else inc)}" stroke="{cabelo}" stroke-width="5" stroke-linecap="round"/>'
    s += f'<path d="M{cx + 2} {cy - 4} Q{cx + 9} {cy + 12} {cx} {cy + 14}" stroke="{tom(PELE, -0.45)}" stroke-width="3" fill="none"/>'
    if expressao == 'sorriso':
        s += f'<path d="M{cx - 12} {cy + 24} Q{cx} {cy + 34} {cx + 12} {cy + 24}" stroke="#6b2a1a" stroke-width="4" fill="none" stroke-linecap="round"/>'
    elif expressao == 'triste':
        s += f'<path d="M{cx - 11} {cy + 30} Q{cx} {cy + 22} {cx + 11} {cy + 30}" stroke="#6b2a1a" stroke-width="4" fill="none" stroke-linecap="round"/>'
    else:
        s += f'<path d="M{cx - 10} {cy + 27} H{cx + 10}" stroke="#6b2a1a" stroke-width="4" stroke-linecap="round"/>'
    s += f'<ellipse cx="{cx - 20}" cy="{cy + 12}" rx="8" ry="5" fill="#d9775a" opacity=".35"/>'
    if barba:
        s += f'<path d="M{cx - 40} {cy + 2} Q{cx - 38} {cy + 70} {cx} {cy + 82} Q{cx + 38} {cy + 70} {cx + 40} {cy + 2} Q{cx + 30} {cy + 20} {cx + 14} {cy + 20} Q{cx} {cy + 12} {cx - 14} {cy + 20} Q{cx - 30} {cy + 20} {cx - 40} {cy + 2} Z" fill="{barba}" stroke="{TINTA}" stroke-width="4"/>'
        s += f'<path d="M{cx - 11} {cy + 30} H{cx + 11}" stroke="#6b2a1a" stroke-width="4"/>'
        for k in range(7):
            x = cx - 26 + k * 9
            s += f'<path d="M{x} {cy + 36} q2 16 -1 30" stroke="{tom(barba, 0.25)}" stroke-width="2.5" fill="none"/>'
    # cabelo / pano
    if pano:
        s += f'<path d="M{cx - 46} {cy - 4} Q{cx - 50} {cy - 64} {cx} {cy - 66} Q{cx + 50} {cy - 64} {cx + 46} {cy - 4} Q{cx + 30} {cy - 36} {cx} {cy - 36} Q{cx - 30} {cy - 36} {cx - 46} {cy - 4} Z" fill="{pano}" stroke="{TINTA}" stroke-width="5"/>'
        s += f'<path d="M{cx - 48} {cy - 30} Q{cx} {cy - 46} {cx + 48} {cy - 30}" stroke="{tom(pano, -0.4)}" stroke-width="8" fill="none"/>'
        s += f'<path d="M{cx - 46} {cy - 6} Q{cx - 64} {cy + 50} {cx - 50} {cy + 90}" stroke="{TINTA}" stroke-width="5" fill="{pano}"/>'
    else:
        s += f'<path d="M{cx - 42} {cy - 6} Q{cx - 46} {cy - 58} {cx} {cy - 56} Q{cx + 46} {cy - 58} {cx + 42} {cy - 6} Q{cx + 28} {cy - 34} {cx} {cy - 30} Q{cx - 28} {cy - 34} {cx - 42} {cy - 6} Z" fill="{cabelo}" stroke="{TINTA}" stroke-width="4"/>'
    return s


def _tunica(larg, alt, cor, y_ombro, faixa=None):
    a = uid('tn')
    d = f'<defs>{lin(a, [(0, tom(cor, 0.3)), (0.45, cor), (1, tom(cor, -0.45))])}</defs>'
    s = d + f'<path d="M{-larg * 0.42} {y_ombro} Q0 {y_ombro - 18} {larg * 0.42} {y_ombro} L{larg * 0.6} {-12} Q0 4 {-larg * 0.6} {-12} Z" fill="url(#{a})" stroke="{TINTA}" stroke-width="6"/>'
    for k, x in enumerate((-0.32, -0.1, 0.12, 0.34)):   # dobras
        s += f'<path d="M{larg * x:.0f} {y_ombro + 70} Q{larg * (x + 0.04):.0f} {(y_ombro + 0) / 2:.0f} {larg * (x + 0.07):.0f} -16" stroke="{tom(cor, -0.35)}" stroke-width="5" fill="none" opacity=".75"/>'
    s += f'<path d="M{-larg * 0.36} {y_ombro + 30} Q{-larg * 0.42} {y_ombro + 200} {-larg * 0.5} -20" stroke="{tom(cor, 0.45)}" stroke-width="7" fill="none" opacity=".55"/>'
    if faixa:
        s += f'<path d="M{-larg * 0.58} -40 Q0 -24 {larg * 0.58} -40 L{larg * 0.6} -14 Q0 2 {-larg * 0.6} -14 Z" fill="{faixa}" stroke="{TINTA}" stroke-width="4"/>'
        for x in range(int(-larg * 0.5), int(larg * 0.5), 22):
            s += f'<path d="M{x} -30 l8 8 l8 -8" stroke="{tom(faixa, 0.5)}" stroke-width="3" fill="none"/>'
    return s


def _braco(x0, y0, x1, y1, cor, mao=True):
    s = f'<path d="M{x0} {y0} L{x1} {y1}" stroke="{TINTA}" stroke-width="44" stroke-linecap="round"/>' \
        f'<path d="M{x0} {y0} L{x1} {y1}" stroke="{cor}" stroke-width="32" stroke-linecap="round"/>' \
        f'<path d="M{x0 - 6} {y0 + 4} L{x1 - 6} {y1}" stroke="{tom(cor, 0.35)}" stroke-width="7" stroke-linecap="round" opacity=".6"/>'
    if mao:
        s += f'<circle cx="{x1}" cy="{y1 + 10}" r="19" fill="{PELE}" stroke="{TINTA}" stroke-width="4"/>'
    return s


def _parte(nome, px, py, conteudo):
    """grupo articulado: o JS gira/move em volta do pivô (px, py) no espaço local do personagem"""
    return f'<g class="pj-{nome}" data-px="{px}" data-py="{py}">{conteudo}</g>'


def _mao(x, y, r=19):
    return (f'<ellipse cx="{x}" cy="{y}" rx="{r}" ry="{r * 1.1:.0f}" fill="{PELE}" stroke="{TINTA}" stroke-width="4"/>'
            f'<path d="M{x - r * 0.6:.0f} {y + r * 0.2:.0f} q{r * 0.3:.0f} {r * 0.6:.0f} {r * 0.9:.0f} {r * 0.4:.0f}" stroke="{tom(PELE, -0.35)}" stroke-width="2.5" fill="none"/>')


def _braco_art(x0, y0, comp, cor, ang=0, mao=True, extra=''):
    """braço desenhado para baixo a partir do ombro (x0,y0); o JS gira em volta do ombro"""
    x1, y1 = x0, y0 + comp
    s = f'<path d="M{x0} {y0} Q{x0 + 8} {y0 + comp * 0.5:.0f} {x1} {y1}" stroke="{TINTA}" stroke-width="46" stroke-linecap="round" fill="none"/>'
    s += f'<path d="M{x0} {y0} Q{x0 + 8} {y0 + comp * 0.5:.0f} {x1} {y1}" stroke="{cor}" stroke-width="34" stroke-linecap="round" fill="none"/>'
    s += f'<path d="M{x0 - 9} {y0 + 10} Q{x0 - 3} {y0 + comp * 0.5:.0f} {x1 - 9} {y1 - 6}" stroke="{tom(cor, 0.4)}" stroke-width="7" stroke-linecap="round" fill="none" opacity=".6"/>'
    s += f'<path d="M{x0 + 10} {y0 + comp * 0.35:.0f} q6 10 2 22" stroke="{tom(cor, -0.4)}" stroke-width="4" fill="none"/>'
    s += f'<path d="M{x1 - 18} {y1 - 6} H{x1 + 18}" stroke="{tom(cor, -0.45)}" stroke-width="7"/>'   # punho da manga
    if mao:
        s += _mao(x1, y1 + 16)
    s += extra
    return f'<g transform="rotate({ang} {x0} {y0})">{s}</g>' if ang else s


def jefte(s=1.0, pose='de_pe', acao='respira', lanca=True):
    """o general: túnica vermelho-escura com barra dourada, couraça de escamas, cinto de couro, manto, lança.
    Partes articuladas: manto, corpo, cabeca, bracoE, bracoD (o JS anima conforme data-acao)."""
    H = 620
    sh = -H + 150
    cor = '#8e2a1c'
    manto = (f'<path d="M-95 {sh} Q-160 {sh + 220} -132 -8 Q-60 6 0 -4 Q60 6 128 -8 Q160 {sh + 220} 95 {sh} Z" fill="#4a4540" stroke="{TINTA}" stroke-width="6"/>'
             f'<path d="M-112 {sh + 120} Q-124 {sh + 270} -104 -18 M108 {sh + 120} Q122 {sh + 270} 100 -18" stroke="#2e2a26" stroke-width="6" fill="none"/>'
             f'<path d="M-90 {sh + 40} Q-120 {sh + 200} -110 {sh + 380}" stroke="#6e6760" stroke-width="7" fill="none" opacity=".6"/>')
    corpo = ''
    for x in (-34, 34):   # pés e sandálias aparecendo sob a túnica
        corpo += (f'<path d="M{x - 26} -4 Q{x - 24} -26 {x} -28 Q{x + 26} -26 {x + 30} -6 L{x + 30} 4 L{x - 26} 4 Z" fill="{tom(PELE, -0.08)}" stroke="{TINTA}" stroke-width="4"/>'
                  f'<path d="M{x - 28} 0 H{x + 32}" stroke="#4a2a12" stroke-width="7"/><path d="M{x - 14} -22 L{x + 16} -6 M{x + 14} -24 L{x - 10} -8" stroke="#5e3316" stroke-width="5"/>')
    corpo += _tunica(260, H, cor, sh, faixa='#d9a32a')
    a = uid('cz')
    corpo += f'<defs>{lin(a, [(0, "#e2c286"), (0.45, "#a3803f"), (1, "#5b4214")])}</defs>'
    corpo += f'<path d="M-84 {sh + 12} Q0 {sh - 6} 84 {sh + 12} L76 {sh + 205} Q0 {sh + 220} -76 {sh + 205} Z" fill="url(#{a})" stroke="{TINTA}" stroke-width="5"/>'
    for r in range(8):
        y = sh + 28 + r * 22
        for k in range(-3, 4):
            x = k * 22 + (11 if r % 2 else 0)
            if abs(x) < 72:
                corpo += f'<path d="M{x - 10} {y} q10 17 20 0" stroke="#4a3410" stroke-width="2.5" fill="{tom("#a3803f", 0.15 - r * 0.04 if x < 0 else -0.1 - r * 0.03)}"/>'
    corpo += f'<path d="M-40 {sh + 20} Q-50 {sh + 110} -44 {sh + 196}" stroke="#fff" stroke-width="6" opacity=".25" fill="none"/>'
    corpo += f'<path d="M-82 {sh + 202} Q0 {sh + 224} 82 {sh + 202} L84 {sh + 232} Q0 {sh + 254} -84 {sh + 232} Z" fill="#5e3316" stroke="{TINTA}" stroke-width="5"/>'
    corpo += f'<rect x="-17" y="{sh + 208}" width="34" height="30" rx="6" fill="#d9a32a" stroke="{TINTA}" stroke-width="4"/><rect x="-8" y="{sh + 216}" width="16" height="14" fill="#8a6414"/>'
    for x in (-60, -40, 50, 66):   # franjas do cinto
        corpo += f'<path d="M{x} {sh + 238} l{-3 if x < 0 else 3} 46" stroke="#5e3316" stroke-width="5" stroke-linecap="round"/><circle cx="{x + (-3 if x < 0 else 3)}" cy="{sh + 288}" r="5" fill="#d9a32a"/>'
    corpo += f'<path d="M0 {sh + 40} Q-6 {sh + 46} 0 {sh + 52}" stroke="#4a3410" stroke-width="3" fill="none"/>'
    bracoE = _braco_art(-92, sh + 28, 175, cor)
    lanca_svg = ''
    if lanca:
        lanca_svg = (f'<path d="M110 {sh + 470} L110 {sh - 280}" stroke="{TINTA}" stroke-width="16"/><path d="M110 {sh + 470} L110 {sh - 280}" stroke="#8a5a33" stroke-width="9"/>'
                     f'<path d="M106 {sh + 400} V{sh - 260}" stroke="#b07a4a" stroke-width="3"/>'
                     f'<path d="M110 {sh - 280} l-18 -14 l18 -84 l18 84 z" fill="#c9c8c0" stroke="{TINTA}" stroke-width="5"/><path d="M110 {sh - 370} V{sh - 300}" stroke="#fff" stroke-width="3" opacity=".7"/>'
                     f'<path d="M98 {sh - 280} h24 v14 h-24z" fill="#5e3316" stroke="{TINTA}" stroke-width="3"/>')
    bracoD = _braco_art(92, sh + 28, 160, cor, ang=-18, extra=_parte('lanca', 110, sh + 470, lanca_svg) if lanca_svg else '')
    cabeca = _cabeca(0, sh - 70, barba='#2e1d12', pano='#c9b48a', expressao='triste' if pose == 'triste' else 'serio')
    cabeca += f'<path d="M-46 {sh - 100} Q0 {sh - 116} 46 {sh - 100}" stroke="#8e2a1c" stroke-width="9" fill="none"/>'   # faixa na testa
    s_ = contato(300, 0)
    s_ += f'<g class="pj" data-acao="{acao}">'
    s_ += _parte('manto', 0, sh, manto)
    s_ += _parte('corpo', 0, 0, corpo + _parte('bracoE', -92, sh + 28, bracoE) + _parte('cabeca', 0, sh - 20, cabeca) + _parte('bracoD', 92, sh + 28, bracoD))
    s_ += '</g>'
    return g(s, s_)


def filha(s=1.0, tamb=True, acao='danca'):
    H = 540
    sh = -H + 140
    cor = '#6b2d6b'
    corpo = ''
    for x in (-24, 24):
        corpo += (f'<path d="M{x - 22} -4 Q{x - 20} -22 {x} -24 Q{x + 22} -22 {x + 26} -4 L{x + 26} 4 L{x - 22} 4 Z" fill="{tom(PELE, -0.05)}" stroke="{TINTA}" stroke-width="4"/>'
                  f'<path d="M{x - 24} 0 H{x + 28}" stroke="#4a2a12" stroke-width="6"/>')
    saia = _tunica(240, H, cor, sh, faixa='#c25a12')
    corpo += saia
    corpo += f'<path d="M-72 {sh + 150} Q0 {sh + 168} 72 {sh + 150}" stroke="#d9a32a" stroke-width="14" fill="none"/><path d="M-72 {sh + 150} Q0 {sh + 168} 72 {sh + 150}" stroke="#8a6414" stroke-width="3" fill="none" stroke-dasharray="6 8"/>'
    corpo += f'<path d="M-30 {sh + 10} L0 {sh + 60} L30 {sh + 10}" stroke="#d9a32a" stroke-width="6" fill="none"/>'   # gola bordada
    for k in range(5):
        corpo += f'<circle cx="{-24 + k * 12}" cy="{sh + 20 + abs(2 - k) * -6 + 12}" r="4" fill="#d9a32a"/>'
    veu = (f'<path d="M-64 {sh - 122} Q-96 {sh + 10} -100 {sh + 160} L-72 {sh + 170} Q-62 {sh} -42 {sh - 40} Z" fill="#c25a12" stroke="{TINTA}" stroke-width="4"/>'
           f'<path d="M-80 {sh + 20} Q-88 {sh + 100} -88 {sh + 150}" stroke="#e08a3a" stroke-width="5" fill="none"/>')
    tamb_svg = ''
    if tamb:
        tamb_svg = f'<g class="pj-tamborim" transform="translate(-122 {sh - 92}) rotate(-15) scale(0.5)">{tamborim(1, 9).replace(contato(260, 0), "")}</g>'
    bracoE = _braco_art(-80, sh + 30, 150, cor, ang=150, extra=tamb_svg.replace(f'translate(-122 {sh - 92})', f'translate(-80 {sh + 200})'))
    bracoD = _braco_art(80, sh + 30, 150, cor, ang=-20)
    cabeca = _cabeca(0, sh - 75, cabelo='#2a160c', feminina=True, expressao='sorriso')
    cabeca += f'<path d="M-52 {sh - 120} Q0 {sh - 152} 52 {sh - 120}" stroke="#c25a12" stroke-width="16" fill="none"/>'
    for k in range(5):
        cabeca += f'<circle cx="{-36 + k * 18}" cy="{sh - 128 - (2 - abs(2 - k)) * 4}" r="5" fill="#d9a32a" stroke="{TINTA}" stroke-width="1.5"/>'
    s_ = contato(240, 0)
    s_ += f'<g class="pj" data-acao="{acao}">'
    s_ += _parte('manto', 0, sh - 100, veu)
    s_ += _parte('corpo', 0, 0, corpo + _parte('bracoD', 80, sh + 30, bracoD) + _parte('cabeca', 0, sh - 20, cabeca) + _parte('bracoE', -80, sh + 30, bracoE))
    s_ += '</g>'
    return g(s, s_)


def figurante(s=1.0, cor='#5e3316', pano='#c9b48a', acao='anda', carga=None, seed=1):
    """pessoa de fundo, com o mesmo acabamento mas menos peças: anda pela cena, leva jarro ou cesto"""
    H = 520; sh = -H + 140
    corpo = _tunica(220, H, cor, sh)
    corpo += f'<path d="M-70 {sh + 160} Q0 {sh + 176} 70 {sh + 160}" stroke="#4a2a12" stroke-width="10" fill="none"/>'
    extra = ''
    if carga == 'jarro':
        extra = (f'<g transform="translate(0 {-sh - 175})"><path d="M-26 0 Q-36 -50 -14 -70 L14 -70 Q36 -50 26 0 Z" fill="#a0552a" stroke="{TINTA}" stroke-width="4"/>'
                 f'<path d="M-16 -40 q-6 20 0 34" stroke="#d08a52" stroke-width="5" fill="none"/></g>')
    bracoE = _braco_art(-75, sh + 28, 150, cor, ang=160 if carga == 'jarro' else 0)
    bracoD = _braco_art(75, sh + 28, 150, cor)
    cabeca = _cabeca(0, sh - 70, barba=('#3a2a1c' if seed % 2 else None), pano=pano)
    cabeca += extra.replace(f'translate(0 {-sh - 175})', f'translate(0 {sh - 120})')
    s_ = contato(220, 0)
    s_ += f'<g class="pj" data-acao="{acao}">'
    s_ += _parte('corpo', 0, 0, corpo + _parte('bracoE', -75, sh + 28, bracoE) + _parte('cabeca', 0, sh - 20, cabeca) + _parte('bracoD', 75, sh + 28, bracoD))
    s_ += '</g>'
    return g(s, s_)


# ================================================================ AMBIENTES (1920 x 1080)
W, H_ = 1920, 1080


def _ceu(cores, estrelas=0, lua=None, seed=1):
    rnd = random.Random(seed)
    a = uid('ceu')
    s = f'<defs>{lin(a, cores, 0, 0, 0, 1)}</defs><rect width="{W}" height="{H_}" fill="url(#{a})"/>'
    for _ in range(estrelas):
        s += f'<circle class="estrela" cx="{rnd.uniform(0, W):.0f}" cy="{rnd.uniform(0, 520):.0f}" r="{rnd.uniform(1, 3):.1f}" fill="#fff" opacity="{rnd.uniform(.35, 1):.2f}"/>'
    if lua:
        x, y = lua; b = uid('lua')
        s += f'<defs>{rad(b, [(0, "#fff6d6", .55), (1, "#fff6d6", 0)], 0.5, 0.5, 0.5)}</defs><circle cx="{x}" cy="{y}" r="200" fill="url(#{b})"/>' \
             f'<circle cx="{x}" cy="{y}" r="58" fill="#f6ecc8" stroke="#d8cfa8" stroke-width="3"/>' \
             f'<circle cx="{x - 18}" cy="{y - 10}" r="12" fill="#e2d6ac"/><circle cx="{x + 16}" cy="{y + 18}" r="8" fill="#e2d6ac"/>'
    return s


def _colinas(y, cor, amp=60, seed=2, passo=160, nevoa=None, textura=0, pedras=0, arbustos=0):
    """morros em camada: degradê (topo claro, base escura), luz no lado esquerdo das encostas, estratos de rocha"""
    rnd = random.Random(seed)
    pts = [(0, y)]
    x = 0
    while x < W + passo:
        x += passo * rnd.uniform(0.6, 1.3); pts.append((x, y - rnd.uniform(0, amp)))
    d = f'M0 {H_} L' + ' L'.join(f'{px:.0f} {py:.0f}' for px, py in pts) + f' L{W} {H_} Z'
    a = uid('mo'); cid = uid('cl')
    s = f'<defs>{lin(a, [(0, tom(cor, 0.12)), (0.35, cor), (1, tom(cor, -0.35))], 0, 0, 0, 1)}<clipPath id="{cid}"><path d="{d}"/></clipPath></defs>'
    s += f'<path d="{d}" fill="url(#{a})"/>'
    s += f'<g clip-path="url(#{cid})">'
    for i in range(1, len(pts)):
        (x0, y0), (x1, y1) = pts[i - 1], pts[i]
        if y1 < y0:   # encosta virada para a luz (esquerda): faixa clara
            s += f'<path d="M{x0:.0f} {y0:.0f} L{x1:.0f} {y1:.0f} L{x1 - 30:.0f} {y1 + 120:.0f} L{x0 - 40:.0f} {y0 + 120:.0f} Z" fill="{tom(cor, 0.16)}" opacity=".55"/>'
        else:         # encosta na sombra
            s += f'<path d="M{x0:.0f} {y0:.0f} L{x1:.0f} {y1:.0f} L{x1 + 20:.0f} {y1 + 140:.0f} L{x0 + 10:.0f} {y0 + 140:.0f} Z" fill="{tom(cor, -0.2)}" opacity=".5"/>'
    for _ in range(textura):
        xx = rnd.uniform(0, W); yy = rnd.uniform(y - amp * 0.6, H_); ww = rnd.uniform(60, 220)
        s += f'<path d="M{xx:.0f} {yy:.0f} q{ww / 2:.0f} {rnd.uniform(-10, 10):.0f} {ww:.0f} {rnd.uniform(-6, 6):.0f}" stroke="{tom(cor, rnd.choice([-0.25, 0.15]))}" stroke-width="{rnd.uniform(2, 5):.1f}" fill="none" opacity=".6"/>'
    for _ in range(pedras):
        xx = rnd.uniform(0, W); yy = rnd.uniform(y, H_); r = rnd.uniform(6, 22) * (0.5 + (yy - y) / (H_ - y + 1))
        s += f'<ellipse cx="{xx:.0f}" cy="{yy:.0f}" rx="{r:.0f}" ry="{r * 0.6:.0f}" fill="{tom(cor, -0.25)}"/><ellipse cx="{xx - r * 0.25:.0f}" cy="{yy - r * 0.2:.0f}" rx="{r * 0.55:.0f}" ry="{r * 0.3:.0f}" fill="{tom(cor, 0.2)}"/>'
    for _ in range(arbustos):
        xx = rnd.uniform(0, W); yy = rnd.uniform(y, H_); r = rnd.uniform(8, 26) * (0.5 + (yy - y) / (H_ - y + 1))
        s += f'<circle cx="{xx:.0f}" cy="{yy - r * 0.5:.0f}" r="{r:.0f}" fill="#5a6a2a"/><circle cx="{xx - r * 0.35:.0f}" cy="{yy - r * 0.8:.0f}" r="{r * 0.5:.0f}" fill="#7d8c3a"/>'
    s += '</g>'
    return s


def _acacia(x, y, k=1.0):
    s = f'<path d="M{x} {y} q{-6 * k} {-80 * k} {-30 * k} {-120 * k} M{x} {y - 60 * k} q{20 * k} {-40 * k} {50 * k} {-70 * k}" stroke="#3b2a1a" stroke-width="{10 * k:.0f}" fill="none" stroke-linecap="round"/>'
    s += f'<g class="copa"><ellipse cx="{x - 10 * k}" cy="{y - 140 * k}" rx="{120 * k}" ry="{30 * k}" fill="#4d5a22" stroke="{TINTA}" stroke-width="3"/>'
    s += f'<ellipse cx="{x - 30 * k}" cy="{y - 150 * k}" rx="{70 * k}" ry="{16 * k}" fill="#6d7d33"/>'
    for i in range(8):
        s += f'<ellipse cx="{x - 110 * k + i * 30 * k:.0f}" cy="{y - 128 * k + (i % 2) * 6:.0f}" rx="{12 * k:.0f}" ry="{5 * k:.0f}" fill="#3d4a1a"/>'
    s += '</g>'
    return s


def _soldado(x, y, k=1.0, cor='#8e2a1c', bandeira=False):
    s = f'<path d="M{x + 12 * k} {y} V{y - 95 * k}" stroke="#3b2a1a" stroke-width="{3.5 * k:.1f}"/><path d="M{x + 12 * k} {y - 95 * k} l-4 4 l4 -14 l4 14 z" fill="#b9b8b0"/>'
    s += f'<path d="M{x - 12 * k} {y} L{x - 9 * k} {y - 45 * k} Q{x} {y - 52 * k} {x + 9 * k} {y - 45 * k} L{x + 12 * k} {y} Z" fill="{cor}" stroke="{TINTA}" stroke-width="2"/>'
    s += f'<circle cx="{x}" cy="{y - 58 * k}" r="{9 * k:.1f}" fill="#b98060" stroke="{TINTA}" stroke-width="2"/><path d="M{x - 9 * k} {y - 60 * k} q{9 * k} {-14 * k} {18 * k} 0" fill="#c9b48a"/>'
    s += f'<ellipse cx="{x - 14 * k}" cy="{y - 30 * k}" rx="{8 * k:.1f}" ry="{12 * k:.1f}" fill="#7a4a22" stroke="{TINTA}" stroke-width="2"/>'
    if bandeira:
        s += f'<path class="bandeira" d="M{x + 12 * k} {y - 95 * k} l{40 * k} {8 * k} l{-6 * k} {14 * k} l{6 * k} {14 * k} l{-40 * k} {-6 * k} z" fill="#b3261e" stroke="{TINTA}" stroke-width="2"/>'
    return s


def _casa(x, base, w, h, cor, luz_janela=False, porta_aberta=False, seed=3, detalhe=True):
    """casa israelita de pedra com teto plano, parapeito, janelinhas e porta de madeira"""
    rnd = random.Random(seed)
    s = f'<rect x="{x}" y="{base - h}" width="{w}" height="{h}" fill="{cor}" stroke="{TINTA}" stroke-width="{4 if detalhe else 2}"/>'
    s += f'<rect x="{x + w}" y="{base - h + 10}" width="{w * 0.18:.0f}" height="{h - 10}" fill="{tom(cor, -0.35)}" stroke="{TINTA}" stroke-width="{4 if detalhe else 2}"/>'
    s += f'<rect x="{x - 6}" y="{base - h - 14}" width="{w + w * 0.18 + 12:.0f}" height="16" fill="{tom(cor, 0.15)}" stroke="{TINTA}" stroke-width="{3 if detalhe else 2}"/>'
    if detalhe:
        for _ in range(int(w * h / 2600)):
            px, py = rnd.uniform(x + 6, x + w - 30), rnd.uniform(base - h + 8, base - 20)
            s += f'<rect x="{px:.0f}" y="{py:.0f}" width="{rnd.uniform(20, 34):.0f}" height="{rnd.uniform(12, 18):.0f}" rx="4" fill="{tom(cor, rnd.uniform(-0.12, 0.1))}" stroke="{tom(cor, -0.3)}" stroke-width="1.5"/>'
    for k in range(rnd.randint(1, 2)):
        wx = x + w * rnd.uniform(0.15, 0.7); wy = base - h * rnd.uniform(0.6, 0.8)
        jc = '#ffc85a' if luz_janela else tom(cor, -0.6)
        s += f'<rect {"class=\"janela\" " if luz_janela else ""}x="{wx:.0f}" y="{wy:.0f}" width="{w * 0.12:.0f}" height="{h * 0.14:.0f}" fill="{jc}" stroke="{TINTA}" stroke-width="2.5"/>'
        if luz_janela:
            s += f'<rect x="{wx - 20:.0f}" y="{wy - 16:.0f}" width="{w * 0.12 + 40:.0f}" height="{h * 0.14 + 32:.0f}" fill="#ffc85a" opacity=".18"/>'
    return s



def camada(prof, conteudo):
    return f'<g class="camada" data-prof="{prof}">{conteudo}</g>'


def fumaca(x, y, cor='#8a8494', n=6, r=16):
    return ''.join(f'<g transform="translate({x} {y})"><circle class="fp" cx="0" cy="0" r="{r}" fill="{cor}"/></g>' for _ in range(n))


def passaros(n=4, cor='#2a2a3a'):
    return ''.join(f'<path class="passaro" d="M-16 0 Q-8 -10 0 0 Q8 -10 16 0" stroke="{cor}" stroke-width="4" fill="none" stroke-linecap="round"/>' for _ in range(n))


def cidade_noite(porta=True):
    """Mizpá à noite: céu estrelado, lua, colinas de Gileade, cidade de pedra no morro e a casa de Jefté à direita com a porta acesa"""
    s = _ceu([(0, '#0c1230'), (0.55, '#23245a'), (0.85, '#4a3a6e'), (1, '#6b4a6a')], estrelas=160, lua=(380, 190), seed=4)
    s += '<g>' + passaros(3, '#141428') + '</g>'
    s += '<g class="camada" data-prof="0.08">' + _colinas(620, '#2f2e55', 70, 5, 220, textura=6) + '</g>'
    s += '<g class="camada" data-prof="0.15">' + _colinas(700, '#29284a', 90, 6, 180, textura=12)
    # cidade no morro, ao longe
    rnd = random.Random(8)
    s += '<path d="M260 760 Q700 600 1180 700 L1180 800 L260 800 Z" fill="#2c2a3e"/>'
    xs = 300
    while xs < 1150:
        w = rnd.uniform(50, 90); h = rnd.uniform(40, 80); b = 760 - (xs - 260) * 0.05 - (60 if 500 < xs < 900 else 20)
        s += _casa(xs, b + 40, w, h, '#4a4558', luz_janela=rnd.random() < 0.5, seed=int(xs), detalhe=False)
        xs += w + rnd.uniform(4, 16)
    s += fumaca(520, 700) + fumaca(860, 690, n=5) + fumaca(1040, 720, n=5)
    s += '<path d="M280 790 L1170 790" stroke="#3a3650" stroke-width="18"/>'   # muralha
    for x in range(290, 1170, 40):
        s += f'<rect x="{x}" y="776" width="20" height="14" fill="#3a3650"/>'
    s += '</g>'
    s += '<g class="camada" data-prof="0.35">' + _colinas(860, '#2e2638', 40, 9, 260, textura=25, pedras=30, arbustos=8)
    # caminho de terra
    s += '<path d="M700 1080 Q860 920 1080 860 L1200 870 Q1000 940 900 1080 Z" fill="#4a3a35"/>'
    for _ in range(40):
        px = rnd.uniform(740, 1150); py = rnd.uniform(880, 1075)
        s += f'<ellipse cx="{px:.0f}" cy="{py:.0f}" rx="{rnd.uniform(4, 12):.0f}" ry="{rnd.uniform(2, 6):.0f}" fill="#5e4c44"/>'
    for k in range(3):   # gente voltando para casa pelo caminho
        s += f'<g transform="translate({760 + k * 90} {1000 - k * 40}) scale({0.16 - k * 0.025:.3f})">{figurante(1, cor=["#5e3316", "#2e6b30", "#6b2d6b"][k], acao="anda", carga="jarro" if k == 1 else None, seed=k).replace("class=\"pj\"", f"class=\"pj\" data-vel=\"{120 + k * 30}\" data-fase=\"{k * 0.7}\"", 1)}</g>'
    s += '</g>'
    # oliveira à esquerda
    s += '<path d="M150 1080 Q170 930 120 860 Q160 880 190 840 Q200 900 230 920 Q210 980 230 1080 Z" fill="#2b2218" stroke="#120a03" stroke-width="4"/>'
    s += '<g class="copa">'
    for cx, cy, r in [(90, 800, 90), (190, 760, 110), (290, 810, 80), (150, 700, 80), (250, 690, 70)]:
        s += f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="#1f2a22" stroke="#120a03" stroke-width="3"/>'
        s += f'<circle cx="{cx - r * 0.3:.0f}" cy="{cy - r * 0.3:.0f}" r="{r * 0.55:.0f}" fill="#2f3d30" opacity=".8"/>'
        for k in range(6):
            a_ = k * 1.05 + cx
            s += f'<ellipse cx="{cx + r * 0.6 * math.cos(a_):.0f}" cy="{cy + r * 0.6 * math.sin(a_):.0f}" rx="10" ry="4" fill="#4a5e44" transform="rotate({k * 37} {cx + r * 0.6 * math.cos(a_):.0f} {cy + r * 0.6 * math.sin(a_):.0f})"/>'
    s += '</g>'
    # casa de Jefté (primeiro plano, à direita)
    cor = '#6e6258'
    s += f'<rect x="1260" y="430" width="560" height="560" fill="{cor}" stroke="{TINTA}" stroke-width="6"/>'
    s += f'<rect x="1820" y="450" width="100" height="540" fill="{tom(cor, -0.45)}" stroke="{TINTA}" stroke-width="6"/>'
    s += f'<rect x="1245" y="408" width="690" height="28" fill="{tom(cor, 0.12)}" stroke="{TINTA}" stroke-width="5"/>'
    for r in range(14):
        y = 440 + r * 40
        for k in range(10):
            x = 1262 + k * 58 + (29 if r % 2 else 0) + rnd.uniform(-4, 4)
            if x < 1800:
                s += f'<rect x="{x:.0f}" y="{y:.0f}" width="{rnd.uniform(46, 56):.0f}" height="34" rx="6" fill="{tom(cor, rnd.uniform(-0.12, 0.08))}" stroke="{tom(cor, -0.35)}" stroke-width="2"/>'
    s += '<rect x="1600" y="520" width="70" height="80" fill="#ffc85a" stroke="#120a03" stroke-width="4"/><rect x="1580" y="500" width="110" height="120" fill="#ffc85a" opacity=".15"/>'
    s += '<path d="M1600 560 H1670 M1635 520 V600" stroke="#5e3316" stroke-width="6"/>'
    # porta com luz
    lz = uid('lz')
    s += f'<defs>{lin(lz, [(0, "#ffd77a", .75), (1, "#ffd77a", 0)], 0, 0, 0, 1)}</defs>'
    s += '<path d="M1330 640 L1330 990 L1500 990 L1500 640 Q1415 560 1330 640 Z" fill="#2a160a" stroke="#120a03" stroke-width="6"/>'
    if porta:
        s += '<path d="M1345 650 L1345 985 L1485 985 L1485 650 Q1415 585 1345 650 Z" fill="#ffcf6a"/>'
        s += f'<path class="luzporta" d="M1345 985 L1485 985 L1700 1080 L1130 1080 Z" fill="url(#{lz})"/>'
        s += '<path d="M1345 650 L1300 680 L1300 1000 L1345 985 Z" fill="#6b3f1d" stroke="#120a03" stroke-width="5"/>'   # folha da porta aberta
        s += '<path d="M1312 700 V990 M1328 690 V990" stroke="#4a2a12" stroke-width="3"/>'
    else:
        s += '<path d="M1345 650 L1345 985 L1485 985 L1485 650 Q1415 585 1345 650 Z" fill="#6b3f1d"/>'
    s += '<rect x="1300" y="985" width="230" height="24" fill="#5a5048" stroke="#120a03" stroke-width="4"/>'
    # jarros na porta
    for x, h in [(1540, 90), (1590, 70)]:
        s += f'<path d="M{x - 26} 990 Q{x - 34} {990 - h * 0.6} {x - 14} {990 - h} L{x + 14} {990 - h} Q{x + 34} {990 - h * 0.6} {x + 26} 990 Z" fill="#a0552a" stroke="#120a03" stroke-width="4"/>' \
             f'<path d="M{x - 18} {990 - h * 0.7} q-6 {h * 0.3} 0 {h * 0.6}" stroke="#d08a52" stroke-width="5" fill="none" opacity=".7"/>'
    return s


def deserto_dia():
    """colinas de Gileade de dia: camadas de morros com estratos, acácias, pedras, estrada e o exército voltando"""
    s = _ceu([(0, '#4f86c2'), (0.55, '#9fc2e0'), (1, '#f2dcaa')], seed=2)
    sol = uid('sol')
    s += f'<defs>{rad(sol, [(0, "#fff6c8", .9), (0.3, "#ffe08a", .45), (1, "#ffe08a", 0)], 0.5, 0.5, 0.5)}</defs><circle cx="1520" cy="190" r="280" fill="url(#{sol})"/><circle cx="1520" cy="190" r="58" fill="#fff6d0"/>'
    for cx, cy, k in [(300, 160, 1.0), (820, 110, 0.7), (1100, 250, 0.8)]:
        s += f'<g class="nuvem" opacity=".85"><ellipse cx="{cx}" cy="{cy}" rx="{110 * k:.0f}" ry="{26 * k:.0f}" fill="#fff"/><ellipse cx="{cx + 40 * k:.0f}" cy="{cy - 18 * k:.0f}" rx="{70 * k:.0f}" ry="{24 * k:.0f}" fill="#fff"/><ellipse cx="{cx - 10 * k:.0f}" cy="{cy + 8 * k:.0f}" rx="{120 * k:.0f}" ry="{12 * k:.0f}" fill="#dbe6f0"/></g>'
    s += passaros(4, '#3a3a4a')
    s += camada(0.06, _colinas(560, '#b9aaa6', 60, 11, 260, textura=8))
    s += camada(0.14, _colinas(650, '#c79d6e', 100, 12, 200, textura=20, pedras=10))
    s += '<g class="camada" data-prof="0.25">' + _colinas(770, '#b37c46', 80, 13, 180, textura=30, pedras=25, arbustos=12)
    s += f'<rect y="560" width="{W}" height="240" fill="#f2dcaa" opacity=".12"/>'   # poeira/névoa ao longe
    s += _colinas(900, '#9c6534', 50, 14, 240, textura=30, pedras=30, arbustos=10) + '</g><g class="camada" data-prof="0.45">'
    s += '<path d="M0 1080 Q600 900 1100 860 Q1500 830 1920 860 L1920 1080 Z" fill="#c8945a"/>'
    s += '<path d="M560 1080 Q900 930 1300 880 L1400 886 Q1060 950 860 1080 Z" fill="#dcb07a"/>'
    rnd = random.Random(21)
    for _ in range(60):
        x = rnd.uniform(560, 1350); yy = rnd.uniform(890, 1075)
        s += f'<ellipse cx="{x:.0f}" cy="{yy:.0f}" rx="{rnd.uniform(2, 6):.0f}" ry="{rnd.uniform(1, 3):.0f}" fill="#a87a4a" opacity=".7"/>'
    s += '<g class="exercito">'
    for k in range(40):   # o exército voltando pela estrada
        t = k / 40; x = 1300 + t * 760 + rnd.uniform(-6, 6); y = 885 - t * 34
        s += '<g class="soldado">' + _soldado(x, y, 0.75 - t * 0.3, rnd.choice(['#8e2a1c', '#7a4a22', '#5e3316']), bandeira=(k in (4, 18, 30))) + '</g>'
    s += '</g>'
    s += _acacia(250, 900, 1.3) + _acacia(1750, 840, 0.8)
    s += '</g><g class="camada" data-prof="0.7">'
    for x, y, r in [(150, 1030, 70), (420, 1050, 40), (1560, 1040, 55), (1840, 1010, 80)]:
        s += f'<path d="M{x - r} {y} Q{x - r * 0.9} {y - r * 0.9} {x - r * 0.1} {y - r} Q{x + r * 0.8} {y - r * 0.9} {x + r} {y} Z" fill="#8a7560" stroke="{TINTA}" stroke-width="4"/>'
        s += f'<path d="M{x - r * 0.7} {y - r * 0.5} Q{x - r * 0.4} {y - r * 0.9} {x} {y - r * 0.85}" stroke="#b7a28a" stroke-width="{r * 0.18:.0f}" fill="none" stroke-linecap="round"/>'
        s += f'<path d="M{x + r * 0.3} {y - r * 0.6} l{r * 0.1:.0f} {r * 0.3:.0f} l{-r * 0.08:.0f} {r * 0.2:.0f}" stroke="#4a3a2a" stroke-width="3" fill="none"/>'
    s += '</g>'
    return s


OBJETOS = {'figurante': figurante, 'tamborim': tamborim, 'espada': espada, 'lamparina': lamparina, 'pergaminho': pergaminho, 'altar': altar,
           'idolo': idolo, 'coroa': coroa, 'jefte': jefte, 'filha': filha}
AMBIENTES = {'cidade_noite': cidade_noite, 'deserto_dia': deserto_dia}

# tamanho natural (em escala 1) para caber nas cenas de papel
ALTURA = {'tamborim': 300, 'espada': 440, 'lamparina': 270, 'pergaminho': 300, 'altar': 470, 'idolo': 450, 'coroa': 210, 'jefte': 700, 'filha': 600}
LARGURA = {'tamborim': 270, 'espada': 160, 'lamparina': 380, 'pergaminho': 400, 'altar': 360, 'idolo': 230, 'coroa': 300, 'jefte': 330, 'filha': 330}
