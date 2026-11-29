"""Gera a página HTML de um vídeo no estilo papel a partir de um arquivo de cenas + transcrição.

uso: python3 -I gerar.py [modulo_de_cenas] [pasta_do_audio] [saida.html]
     (padrão: cenas_dizimo, audio/, pagina.html)
"""
import os, sys, json, re, html
AQUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, AQUI)
from icones import ICONES, R, N, G, O, P, S, B, T
import ilustra
import importlib
MOD = sys.argv[1] if len(sys.argv) > 1 else 'cenas_dizimo'
AUDIO = sys.argv[2] if len(sys.argv) > 2 else os.path.join(AQUI, 'audio')
SAIDA = sys.argv[3] if len(sys.argv) > 3 else os.path.join(AQUI, 'pagina.html')
_m = importlib.import_module(MOD)
CENAS, FIM, CORRIGE, CORRIGE_SEQ = _m.CENAS, _m.FIM, _m.CORRIGE, _m.CORRIGE_SEQ

limpa = lambda w: re.sub(r'[^\wà-ÿÀ-ß%-]', '', w.lower())

# ---------------------------------------------------------------- palavras com tempo
segs = json.load(open(os.path.join(AUDIO, 'transcricao.json')))
ws = [{'w': w['w'].strip(), 's': w['s'], 'e': w['e']} for s in segs for w in s['words']]
out, i = [], 0
while i < len(ws):
    feito = False
    for src, dst in CORRIGE_SEQ:
        if tuple(limpa(x['w']) for x in ws[i:i + len(src)]) == src:
            pont = re.findall(r'[.,?!]+$', ws[i + len(src) - 1]['w'])
            for k, d in enumerate(dst):
                o = ws[min(i + k, i + len(src) - 1)]
                out.append({'w': d + (pont[0] if pont and k == len(dst) - 1 else ''), 's': o['s'], 'e': o['e']})
            i += len(src); feito = True; break
    if not feito:
        w = dict(ws[i]); base = w['w']
        if base in CORRIGE:
            w['w'] = CORRIGE[base]
        else:
            nu = base.rstrip('.,?!'); pont = base[len(nu):]
            if nu in CORRIGE:
                w['w'] = CORRIGE[nu] + pont
        if w['w']:
            out.append(w)
        i += 1
PAL = out


def acha(trig, a, b, padrao):
    if trig is None:
        return padrao
    tl = trig.lower()
    for w in PAL:
        if a - 0.05 <= w['s'] < b and limpa(w['w']).startswith(limpa(tl)):
            return w['s']
    print('  aviso: gatilho não achado', repr(trig), 'na cena', a)
    return padrao


# ---------------------------------------------------------------- montagem
POS = {1: [960], 2: [640, 1280], 3: [470, 960, 1450], 4: [350, 750, 1170, 1570], 5: [250, 600, 960, 1320, 1670]}
ESC = {1: 1.55, 2: 1.55, 3: 1.42, 4: 1.22, 5: 1.02}
cenas_html, desenhos, cenas_js = [], [], []
EVENTOS = {'cenas': [], 'objetos': [], 'tags': [], 'acoes': [], 'sons': []}
PUFF = '<g class="puff" style="opacity:0">' + ''.join(f'<circle cx="{(i - 3) * 14}" cy="-8" r="{14 + (i % 3) * 5}" fill="#d9c09a"/>' for i in range(7)) + '</g>'


def com_acao(svg_obj, op_acao):
    """põe data-tacao/data-vel/data-fase no personagem"""
    if not op_acao:
        return svg_obj
    attrs = ' '.join(f'data-{k}="{v}"' for k, v in op_acao.items())
    return svg_obj.replace('class="pj"', f'class="pj" {attrs}', 1)





def frase_html(pal, chaves):
    """agrupa palavras-chave em etiquetas e devolve spans com data-t"""
    toks = [limpa(p['w']) for p in pal]
    marca = [None] * len(pal)
    for ch in chaves:
        cls = 'n' if ch.startswith('~') else 'k'
        alvo = [limpa(x) for x in ch.lstrip('~').split()]
        for j in range(len(toks) - len(alvo) + 1):
            if toks[j:j + len(alvo)] == alvo and all(m is None for m in marca[j:j + len(alvo)]):
                for k in range(len(alvo)):
                    marca[j + k] = (cls, j)
    partes, j = [], 0
    while j < len(pal):
        if marca[j]:
            cls, ini = marca[j]; grupo = []
            while j < len(pal) and marca[j] == (cls, ini):
                grupo.append(pal[j]); j += 1
            txt = ' '.join(html.escape(p['w']) for p in grupo)
            m = re.match(r'^(.*?)([.,?!;:]*)$', txt)
            EVENTOS['tags'].append(round(grupo[0]['s'], 2))
            partes.append(f'<span class="p {cls}" data-t="{grupo[0]["s"]:.2f}">{m.group(1)}</span>'
                          + (f'<span class="p" data-t="{grupo[-1]["s"]:.2f}">{m.group(2)}</span>' if m.group(2) else ''))
        else:
            partes.append(f'<span class="p" data-t="{pal[j]["s"]:.2f}">{html.escape(pal[j]["w"])}</span>')
            j += 1
    return ' '.join(partes)


def paginas(pal, a, b, maxp=24):
    """divide as palavras da cena em páginas que cabem na tela (quebra no fim das frases)"""
    frases, cur = [], []
    for p in pal:
        cur.append(p)
        if p['w'][-1:] in '.?!':
            frases.append(cur); cur = []
    if cur:
        frases.append(cur)
    pags, cur = [], []
    for f in frases:
        if cur and len(cur) + len(f) > maxp:
            pags.append(cur); cur = []
        cur += f
    if cur:
        pags.append(cur)
    res = []
    for k, pg in enumerate(pags):
        ini = a if k == 0 else pg[0]['s'] - 0.15
        fim = pags[k + 1][0]['s'] - 0.15 if k + 1 < len(pags) else b
        res.append((pg, ini, fim))
    return res


for ci, (a, b, ref, icones, chaves) in enumerate(CENAS):
    cid = f'c{ci}'
    pal = [p for p in PAL if a - 0.05 <= p['s'] < b]
    svg = []
    if icones == 'linha_do_tempo':
        svg.append('<g class="ic" id="%s_tl">' % cid)
        svg.append('<path class="tinta" style="stroke:#7a4a22;stroke-width:16" d="M240 330 Q960 280 1680 330"/>')
        svg.append('</g>')
        desenhos.append([f'#{cid}_tl', a + 0.2, 2.2])
        marcos = [(300, 326, 'Gênesis', 'Gênesis'), (640, 310, 'a Lei', 'até'), (960, 305, 'os Profetas', 'Cartas'),
                  (1280, 310, 'Jesus', 'dos'), (1620, 326, 'os Apóstolos', 'Apóstolos')]
        for k, (x, y, rot, trig) in enumerate(marcos):
            tt = acha(trig, a, b, a + 3)
            svg.append(f'<g class="ic" id="{cid}_m{k}"><circle class="tinta" data-cor="{R}" cx="{x}" cy="{y}" r="22"/>'
                       f'<text class="rot" x="{x}" y="{y + 90}" text-anchor="middle">{rot}</text></g>')
            desenhos.append([f'#{cid}_m{k}', tt, 0.5])
        topo = 560
    elif isinstance(icones, dict) and 'img' in icones:
        # IMAGEM REALISTA (gerada por IA) em tela cheia + câmera + efeitos de luz + troca de imagem na fala
        IMG = lambda f: f'<image href="{f}" x="0" y="0" width="1920" height="1080" preserveAspectRatio="xMidYMid slice"/>'
        svg.append(IMG(icones['img']))
        for f2, trig2 in icones.get('trocas', []):
            t2 = acha(trig2, a, b, (a + b) / 2)
            svg.append(f'<g class="troca" data-t="{t2:.2f}" style="opacity:0">{IMG(f2)}</g>')
        for fx in icones.get('fx', []):
            tipo, x, y = fx[:3]
            if tipo == 'brilho':
                cor = fx[3] if len(fx) > 3 else '#ffb347'
                gid = ilustra.uid('br')
                svg.append(f'<defs><radialGradient id="{gid}"><stop offset="0" stop-color="{cor}" stop-opacity=".55"/><stop offset="1" stop-color="{cor}" stop-opacity="0"/></radialGradient></defs>'
                           f'<circle class="brilho" cx="{x}" cy="{y}" r="{fx[4] if len(fx) > 4 else 260}" fill="url(#{gid})" style="mix-blend-mode:screen"/>')
            elif tipo == 'fumaca':
                svg.append(ilustra.fumaca(x, y, cor='#cfc7bd', n=7, r=22).replace('<circle', '<circle opacity=".5"'))
            elif tipo == 'abre':   # luz de porta que se abre: (abre, x0, y0, x1, y1, palavra)
                x1, y1, trig = fx[3], fx[4], fx[5]
                tt = acha(trig, a, b, a + 1)
                gid = ilustra.uid('pa')
                svg.append(f'<defs><linearGradient id="{gid}" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#ffd27a"/><stop offset="1" stop-color="#ffb347"/></linearGradient>'
                           f'<radialGradient id="{gid}r"><stop offset="0" stop-color="#ffcf6a" stop-opacity=".7"/><stop offset="1" stop-color="#ffcf6a" stop-opacity="0"/></radialGradient></defs>'
                           f'<g class="troca" data-t="{tt:.2f}" style="opacity:0;mix-blend-mode:screen">'
                           f'<rect class="brilho" x="{x}" y="{y}" width="{x1 - x}" height="{y1 - y}" fill="url(#{gid})" opacity=".9"/>'
                           f'<path d="M{x} {y1} L{x1} {y1} L{x1 + 260} 1080 L{x - 260} 1080 Z" fill="url(#{gid}r)"/>'
                           f'<circle cx="{(x + x1) / 2}" cy="{(y + y1) / 2}" r="{(x1 - x) * 1.6}" fill="url(#{gid}r)"/></g>')
            elif tipo == 'faiscas':
                svg.append(''.join(f'<g transform="translate({x + (k % 5 - 2) * 18} {y})"><circle class="fp faisca" cx="0" cy="0" r="3" fill="#ffcf5a"/></g>' for k in range(10)))
        topo = None
        EVENTOS.setdefault('sons_cena', []).append({'a': a, 'b': b, 'som': icones.get('som', [])})
    elif isinstance(icones, dict):
        # AMBIENTE: ilustração em tela cheia + objetos detalhados posicionados + frase na faixa de pergaminho
        svg.append(f'<g class="ambfundo">{ilustra.AMBIENTES[icones["amb"]](**icones.get("op", {}))}</g>')
        for k, it in enumerate(icones.get('itens', [])):
            nome, x, y, esc, trig = it[:5]
            op = dict(it[5]) if len(it) > 5 else {}
            tt = acha(trig, a, b, a + 0.3 + 0.4 * k)
            gid = f'{cid}_d{k}'
            extra = {}
            if 'tacao' in op:
                extra['tacao'] = f"{acha(op.pop('tacao'), a, b, a + 2):.2f}"
            for kk in ('vel', 'fase'):
                if kk in op:
                    extra[kk] = op.pop(kk)
            fundo = op.pop('fundo', False)
            obj = com_acao(ilustra.OBJETOS[nome](esc, **op), extra)
            if 'tacao' in extra:
                EVENTOS['acoes'].append({'acao': op.get('acao', ''), 't': float(extra['tacao'])})
            if not fundo:
                EVENTOS['objetos'].append({'nome': nome, 't': round(tt, 2)})
            if fundo:
                svg.append(f'<g transform="translate({x} {y})">{obj}</g>')
                continue
            svg.append(f'<g class="ic det" id="{gid}"><g transform="translate({x} {y})">{obj}</g></g><g transform="translate({x} {y})">{PUFF}</g>')
            desenhos.append([f'#{gid}', tt, 0.7, 'pop'])
        topo = None
    elif icones:
        n = len(icones); xs = POS[n]; e = ESC[n]; cy = 285
        for k, (nome, rot, trig, op) in enumerate(icones):
            op = dict(op); xt = op.pop('x', None)
            tt = acha(trig, a, b, a + 0.25 + 0.35 * k)
            if nome.startswith('D:'):
                esc_d = op.pop('esc', 1.0)
                gid = f'{cid}_i{k}'
                alt = ilustra.ALTURA.get(nome[2:], 300)
                larg = 1500 / n
                k_esc = min(480 / alt, larg * 0.85 / ilustra.LARGURA.get(nome[2:], 300)) * esc_d
                extra = {}
                if 'tacao' in op:
                    extra['tacao'] = f"{acha(op.pop('tacao'), a, b, a + 2):.2f}"
                obj = com_acao(ilustra.OBJETOS[nome[2:]](k_esc, **op), extra)
                EVENTOS['objetos'].append({'nome': nome[2:], 't': round(tt, 2)})
                if 'tacao' in extra:
                    EVENTOS['acoes'].append({'acao': op.get('acao', ''), 't': float(extra['tacao'])})
                svg.append(f'<g class="ic det" id="{gid}"><g transform="translate({xs[k]} {cy + 150 * e})">{obj}</g></g><g transform="translate({xs[k]} {cy + 150 * e})">{PUFF}</g>')
                desenhos.append([f'#{gid}', tt, 0.7, 'pop'])
                if rot:
                    svg.append(f'<g class="ic" id="{gid}r"><text class="rot" x="{xs[k]}" y="{cy + 150 * e + 52}" text-anchor="middle">{html.escape(rot)}</text></g>')
                    desenhos.append([f'#{gid}r', tt + 0.5, 0.4])
                continue
            EVENTOS['objetos'].append({'nome': 'traco:' + nome, 't': round(tt, 2)})
            g = ICONES[nome](**op)
            gid = f'{cid}_i{k}'
            svg.append(f'<g class="ic" id="{gid}" transform="translate({xs[k]} {cy}) scale({e})">{g}</g>')
            desenhos.append([f'#{gid}', tt, 1.0])
            if rot:
                svg.append(f'<g class="ic" id="{gid}r"><text class="rot" x="{xs[k]}" y="{cy + 150 * e + 52}" text-anchor="middle">{html.escape(rot)}</text></g>')
                desenhos.append([f'#{gid}r', tt + 0.5, 0.4])
            if xt:
                tx = tt + float(xt[2:]) if xt.startswith('@+') else acha(xt, a, b, tt + 0.8)
                svg.append(f'<g class="ic" id="{gid}x" transform="translate({xs[k]} {cy}) scale({e})">{ICONES["x"]()}</g>')
                desenhos.append([f'#{gid}x', tx, 0.45])
        topo = 610
    else:
        topo = 380
    if ref:
        svg_ref = f'<div class="ref" data-t="{a + 0.2:.2f}">{html.escape(ref)}</div>'
    else:
        svg_ref = ''
    if topo is None:   # ambiente: frase na faixa de baixo
        pags = ''.join(f'<div class="frase faixa" data-ini="{pi:.2f}" data-fim="{pf:.2f}">{frase_html(pg, chaves)}</div>'
                       for pg, pi, pf in paginas(pal, a, b, 16))
        cam = icones.get('cam', 'in') if isinstance(icones, dict) else 'in'
        cenas_html.append(f'<div class="cena amb" id="{cid}" data-a="{a}" data-b="{b}" data-cam="{cam}"><svg class="des ambsvg" viewBox="0 0 1920 1080">{"".join(svg)}</svg>{svg_ref}{pags}</div>')
    else:
        pags = ''.join(f'<div class="frase" style="top:{topo}px" data-ini="{pi:.2f}" data-fim="{pf:.2f}">{frase_html(pg, chaves)}</div>'
                       for pg, pi, pf in paginas(pal, a, b))
        cenas_html.append(f'<div class="cena" id="{cid}" data-a="{a}" data-b="{b}"><svg class="des">{"".join(svg)}</svg>{svg_ref}{pags}</div>')
    cenas_js.append([cid, a, b])
    EVENTOS['cenas'].append({'a': round(a, 2), 'b': round(b, 2), 'amb': icones.get('amb') if isinstance(icones, dict) else None})

modelo = open(os.path.join(AQUI, 'modelo.html')).read()
pagina = modelo.replace('<!--CENAS-->', '\n'.join(cenas_html)).replace('/*DADOS*/', 'const CENAS = %s; const DESENHOS = %s; const FIM = %s;' % (
    json.dumps(cenas_js), json.dumps(desenhos), FIM))
open(SAIDA, 'w').write(pagina)
EVENTOS['fim'] = FIM
EVENTOS['sons'] = getattr(_m, 'SONS', [])
json.dump(EVENTOS, open(SAIDA.replace('.html', '.eventos.json'), 'w'), ensure_ascii=False, indent=1)
print('ok:', len(CENAS), 'cenas,', len(desenhos), 'desenhos')
