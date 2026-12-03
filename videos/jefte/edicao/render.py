"""Renderiza o vídeo do Jefté: cenas com câmera lenta, vinhetas e elementos que surgem
em aquarela, e um pergaminho com as frases sendo escritas.

usage: python3 -I render.py INI FIM saida.mp4      (segundos)
"""
import sys, os, json, functools
import cv2, numpy as np, subprocess
from PIL import Image, ImageDraw, ImageFont

AQUI = os.path.dirname(os.path.abspath(__file__))
PROJ = os.environ.get('PROJ', AQUI)          # pasta com roteiro.py e frases.txt do vídeo
sys.path.insert(0, AQUI); sys.path.insert(0, PROJ)
from roteiro import SHOTS, FIM, CORTES

W, H, FPS = 1920, 1080, 30
IMG = os.path.join(PROJ, '..', 'imagens')
FONTE = os.path.join(AQUI, '..', '..', 'novo-video', 'teste', 'fontes', 'merriweather.ttf')
XF = 0.8  # crossfade entre cenas
ESCREVE = os.environ.get('ESCREVE') == '1'  # 1 = letra por letra
MAO = os.environ.get('MAO')  # imagem da mão com lápis: liga a mão desenhando vinhetas e elementos
S = 1920 / 1672
rng = np.random.default_rng(3)

def ease(x):
    x = min(max(x, 0.0), 1.0); return x * x * (3 - 2 * x)

@functools.lru_cache(maxsize=None)
def carregar(n):
    nome = f'{n:02d}.png' if isinstance(n, int) else f'{n}.png'
    return cv2.resize(cv2.imread(os.path.join(IMG, nome)), (W, H), interpolation=cv2.INTER_CUBIC)

def warp(img, cx, cy, z):
    hw, hh = W / (2 * z), H / (2 * z)
    cx = min(max(cx, hw), W - hw); cy = min(max(cy, hh), H - hh)
    M = np.float32([[z, 0, W / 2 - z * cx], [0, z, H / 2 - z * cy]])
    return cv2.warpAffine(img, M, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)

# ---------------------------------------------------------------- tomadas
class Cena:
    def __init__(self, n, cam, t0, t1):
        self.img = carregar(n); self.cam = cam; self.t0, self.t1 = t0, t1
    def frame(self, t):
        p = ease((t - self.t0 + XF) / (self.t1 - self.t0 + 2 * XF))
        c = self.cam
        if c == 'in': return warp(self.img, W / 2, H / 2, 1.0 + 0.10 * p)
        if c == 'out': return warp(self.img, W / 2, H / 2, 1.10 - 0.10 * p)
        if c == 'dir': return warp(self.img, W * (0.42 + 0.16 * p), H / 2, 1.13)
        if c == 'esq': return warp(self.img, W * (0.58 - 0.16 * p), H / 2, 1.13)
        if c == 'cima': return warp(self.img, W / 2, H * (0.58 - 0.16 * p), 1.13)
        return self.img

class Painel:
    """Uma vinheta sozinha, grande, sobre a própria imagem desfocada."""
    def __init__(self, n, idx, t0, t1):
        img = carregar(n); c = CORTES[n]
        xs = [0, int(c[0] * S), int(c[1] * S), W]
        crop = img[40:H - 40, xs[idx] + 20:xs[idx + 1] - 20]
        h = H - 70; w = int(crop.shape[1] * h / crop.shape[0])
        crop = cv2.resize(crop, (w, h), interpolation=cv2.INTER_CUBIC)
        bg = (cv2.GaussianBlur(img, (0, 0), 30).astype(np.float32) * 0.5).astype(np.uint8)
        x = (W - w) // 2; y = 35
        sh = np.zeros((H, W), np.float32); sh[y + 12:y + h + 12, x + 12:x + w + 12] = 1
        sh = cv2.GaussianBlur(sh, (0, 0), 18)[..., None] * 0.6
        bg = (bg * (1 - sh)).astype(np.uint8)
        bg[y:y + h, x:x + w] = crop
        self.img = bg; self.t0, self.t1 = t0, t1
    def frame(self, t):
        p = ease((t - self.t0 + XF) / (self.t1 - self.t0 + 2 * XF))
        return warp(self.img, W / 2, H / 2, 1.0 + 0.06 * p)

def papel_limpo(img, obj):
    """Papel sem os desenhos: média borrada do papel em volta, com textura."""
    bgm = (1 - obj).astype(np.float32)
    num = cv2.GaussianBlur(img.astype(np.float32) * bgm[..., None], (0, 0), 60)
    den = cv2.GaussianBlur(bgm, (0, 0), 60)[..., None] + 1e-4
    pap = np.median(img[obj == 0].reshape(-1, 3), axis=0).astype(np.float32)
    k = 0.03
    clean = (num + pap * k) / (den + k)
    noise = cv2.GaussianBlur(rng.normal(0, 1, (H, W)).astype(np.float32), (0, 0), 1.3) * 3
    clean = clean + noise[..., None]
    o = cv2.GaussianBlur(obj.astype(np.float32), (0, 0), 6)[..., None]
    return img.astype(np.float32) * (1 - o) + clean * o

class Revela:
    """Vinhetas (div) ou elementos (elem) que surgem em aquarela, um de cada vez."""
    DUR = 2.0
    def __init__(self, n, tipo, op, t0, t1):
        img = carregar(n); self.t0, self.t1 = t0, t1
        self.col = img.astype(np.float32)
        yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
        if tipo == 'div':
            c = CORTES[n]; xs = [0, int(c[0] * S), int(c[1] * S), W]
            obj = np.zeros((H, W), np.uint8); obj[38:H - 38, 38:W - 38] = 1
            lab = np.full((H, W), -1, np.int32)
            for i in range(3): lab[:, xs[i]:xs[i + 1]] = i
            lab[obj == 0] = -1
            regs = [((xs[i] + xs[i + 1]) / 2, H / 2, op[i]) for i in range(3)]
        else:
            l = cv2.cvtColor(img, cv2.COLOR_BGR2LAB).astype(np.float32)
            L = l[..., 0]; pap = np.median(l[L > np.percentile(L, 60)], axis=0)
            d = cv2.GaussianBlur(np.sqrt(((l - pap) ** 2 * [1, 2, 2]).sum(-1)), (0, 0), 3)
            obj = (d > 26).astype(np.uint8); m = 42
            obj[:m] = 0; obj[-m:] = 0; obj[:, :m] = 0; obj[:, -m:] = 0
            obj = cv2.dilate(obj, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (31, 31)))
            regs = [(x * S, y * S, t) for x, y, t in op]
            dist = np.stack([(xx - x) ** 2 + (yy - y) ** 2 for x, y, _ in regs])
            vor = np.argmin(dist, 0).astype(np.int32)
            nc, comp = cv2.connectedComponents(obj)
            lab = np.full((H, W), -1, np.int32)
            for c in range(1, nc):
                sel = comp == c
                if sel.sum() < 4000: obj[sel] = 0; continue
                bc = np.bincount(vor[sel], minlength=len(regs))
                if np.sort(bc)[-2] > 0.2 * bc.sum(): lab[sel] = vor[sel]   # vários objetos grudados
                else: lab[sel] = bc.argmax()
        self.base = papel_limpo(img, obj)
        blob = cv2.GaussianBlur(rng.random((H, W)).astype(np.float32), (0, 0), 35)
        blob = (blob - blob.min()) / (blob.max() - blob.min())
        TC = np.full((H, W), 1e9, np.float32); FIELD = np.zeros((H, W), np.float32)
        for i, (x, y, t) in enumerate(regs):
            sel = lab == i
            if not sel.any(): continue
            dd = np.sqrt((xx - x) ** 2 + (yy - y) ** 2); dd = dd / dd[sel].max()
            FIELD[sel] = (dd * 0.6 + blob * 0.4)[sel]
            TC[sel] = t
        self.TC, self.FIELD = TC, FIELD
        self.regs = regs; self.fim = max(t for _, _, t in regs) + self.DUR + 0.2
        self.tipo = tipo
        # câmera: aproxima da parte que está surgindo, devagar
        n_fr = int((t1 - t0 + 2 * XF) * FPS) + 2
        cam = np.array([W / 2, H / 2, 1.0]); self.cams = []
        zoom = 1.10 if tipo == 'div' else 1.06
        for k in range(n_fr):
            t = t0 - XF + k / FPS
            alvo = np.array([W / 2, H / 2, 1.0])
            ativos = [r for r in regs if r[2] <= t < r[2] + 6.0]
            if ativos and t < self.fim + 3:
                x, y, _ = ativos[-1]; alvo = np.array([x, y, zoom])
            cam = cam + (alvo - cam) * 0.025
            self.cams.append(cam.copy())
    def frame(self, t):
        if t >= self.fim:
            f = self.col.astype(np.uint8)
        else:
            dt = (t - self.TC) / self.DUR
            m = np.clip((dt * 1.35 - self.FIELD) / 0.3, 0, 1); m = (m * m * (3 - 2 * m))[..., None]
            f = (self.base * (1 - m) + self.col * m).astype(np.uint8)
        k = min(max(int(round((t - self.t0 + XF) * FPS)), 0), len(self.cams) - 1)
        cx, cy, z = self.cams[k]
        return warp(f, cx, cy, z)

def fazer(i):
    t0, n, tipo, op = SHOTS[i]
    t1 = SHOTS[i + 1][0] if i + 1 < len(SHOTS) else FIM + 1
    if tipo == 'cena': return Cena(n, op, t0, t1)
    if tipo == 'painel': return Painel(n, op, t0, t1)
    if MAO:
        import desenho; desenho.MAO = MAO
        return desenho.Desenha(n, tipo, op, t0, t1)
    return Revela(n, tipo, op, t0, t1)

_cache = {}
def tomada(i):
    if i not in _cache:
        for k in list(_cache):
            if k < i - 1: del _cache[k]
        _cache[i] = fazer(i)
    return _cache[i]

def quadro_fundo(t):
    starts = [s[0] for s in SHOTS]
    i = max(k for k, s in enumerate(starts) if s <= t) if t >= 0 else 0
    f = tomada(i).frame(t)
    if i + 1 < len(SHOTS) and t > starts[i + 1] - XF / 2:
        a = ease((t - (starts[i + 1] - XF / 2)) / XF)
        f = cv2.addWeighted(f, 1 - a, tomada(i + 1).frame(t), a, 0)
    elif i > 0 and t < starts[i] + XF / 2:
        a = ease((t - (starts[i] - XF / 2)) / XF)
        f = cv2.addWeighted(tomada(i - 1).frame(t), 1 - a, f, a, 0)
    return f

# ---------------------------------------------------------------- pergaminho
def fonte(sz, peso):
    F = ImageFont.truetype(FONTE, sz)
    try: F.set_variation_by_axes([peso, 100, 36])
    except Exception: pass
    return F

FT = fonte(54, 800)
TINTA = (52, 30, 14); VERM = (172, 20, 26)
MAXW = 1240; LH = 72
Y_TOPO = None  # posição fixa do pergaminho (versão vertical)

def tokens(txt):
    """Palavras como listas de pedaços (texto, vermelho): 'abre.' = [('abre', True), ('.', False)]."""
    pal, red, cola = [], False, False
    for parte in txt.split('*'):
        if parte:
            ws = parte.split(' ')
            for j, w in enumerate(ws):
                if not w: continue
                if j == 0 and cola and pal and not parte.startswith(' '): pal[-1].append((w, red))
                else: pal.append([(w, red)])
            cola = not parte.endswith(' ')
        red = not red
    return pal

def pergaminho_img(pw, ph):
    r = np.random.default_rng(pw * 7 + ph)
    base = np.array([196, 226, 240], np.float32)  # BGR creme
    n1 = cv2.GaussianBlur(r.normal(0, 1, (ph, pw)).astype(np.float32), (0, 0), 25) * 14
    n2 = cv2.GaussianBlur(r.normal(0, 1, (ph, pw)).astype(np.float32), (0, 0), 1.5) * 5
    img = base + (n1 + n2)[..., None]
    yy, xx = np.mgrid[0:ph, 0:pw].astype(np.float32)
    ed = np.minimum(np.minimum(xx, pw - 1 - xx), np.minimum(yy, ph - 1 - yy))
    edn = cv2.GaussianBlur(r.normal(0, 1, (ph, pw)).astype(np.float32), (0, 0), 6) * 6
    burn = np.clip(1 - (ed + edn) / 40, 0, 1) ** 1.6
    img = img * (1 - burn[..., None] * 0.55) + np.array([30, 70, 120], np.float32) * burn[..., None] * 0.25
    alpha = np.clip((ed + edn - 3) / 4, 0, 1)
    rgba = np.dstack([np.clip(img, 0, 255), alpha * 255]).astype(np.uint8)
    return rgba

def rolo(h):
    w = 34; xx = np.linspace(-1, 1, w)
    sh = np.sqrt(np.clip(1 - xx ** 2, 0, 1))
    col = np.array([40, 75, 120], np.float32)[None, None, :] * (0.45 + 0.75 * sh)[None, :, None]
    img = np.repeat(col, h, 0)
    a = np.full((h, w), 255, np.float32)
    cap = 10
    img[:cap] *= 0.7; img[-cap:] *= 0.7
    return np.dstack([np.clip(img, 0, 255), a]).astype(np.uint8)

class Frase:
    def __init__(self, s, e, txt, prox):
        self.s, self.e = s, e
        pal = tokens(txt)
        sp = FT.getlength(' ')
        linhas, cur, cw = [], [], 0
        wl = lambda w: sum(FT.getlength(p) for p, _ in w)
        for w in pal:
            lw = wl(w)
            if cur and cw + sp + lw > MAXW: linhas.append(cur); cur, cw = [], 0
            cw += (sp if cur else 0) + lw; cur.append(w)
        linhas.append(cur)
        larg = [sum(wl(w) for w in l) + sp * (len(l) - 1) for l in linhas]
        self.pw = int(max(larg) + 150); self.ph = int(len(linhas) * LH + 62)
        txt_img = Image.new('RGBA', (self.pw, self.ph), (0, 0, 0, 0)); d = ImageDraw.Draw(txt_img)
        self.chars = []  # (linha, x_fim, y0, y1)
        y = 30
        for li, l in enumerate(linhas):
            x = (self.pw - larg[li]) / 2; self.lx = x
            for w in l:
                for p, r in w:
                    cor = VERM if r else TINTA
                    d.text((x + 1.2, y + 1.5), p, font=FT, fill=cor + (70,))
                    d.text((x, y), p, font=FT, fill=cor + (255,))
                    for k in range(len(p)):
                        self.chars.append((li, x + FT.getlength(p[:k + 1]), y, y + LH))
                    x += FT.getlength(p)
                x += sp
            y += LH
        t = np.array(txt_img).astype(np.float32)
        self.txt_rgb = t[..., [2, 1, 0]]; self.txt_a = t[..., 3] / 255
        self.linhas_y = [(30 + li * LH, 30 + (li + 1) * LH) for li in range(len(linhas))]
        self.linhas_x0 = [(self.pw - lw) / 2 for lw in larg]
        p = pergaminho_img(self.pw, self.ph).astype(np.float32)
        self.pap_rgb = p[..., :3]; self.pap_a = p[..., 3] / 255
        self.rolo = rolo(self.ph + 26).astype(np.float32)
        self.abre = s - 0.7
        fecha = max(e + 2.5, s + 3.5)
        if prox is not None: fecha = min(fecha, prox - 1.0)
        fecha = max(fecha, s + 1.2)
        if prox is not None: fecha = min(fecha, prox - 0.45)   # nunca encosta na próxima frase
        self.fecha = fecha
        self.e = min(self.e, fecha - 0.4)                      # termina de escrever antes de sumir
    def ativo(self, t):
        return self.abre <= t < self.fecha + 0.45
    def desenha(self, f, t):
        o = ease((t - self.abre) / 0.55)
        fade = 1 - ease((t - self.fecha) / 0.45)
        if fade <= 0 or o <= 0: return
        pw, ph = self.pw, self.ph
        vis = max(2, int(pw * o)); xa = (pw - vis) // 2
        X = (W - pw) // 2; Y = H - ph - 48 if Y_TOPO is None else Y_TOPO
        # sombra
        al = self.pap_a.copy(); al[:, :xa] = 0; al[:, xa + vis:] = 0
        # texto escrito: progresso por letra
        prog = (t - self.s) / max(0.3, self.e - self.s)
        if not ESCREVE: prog = 1.0   # frase inteira já aparece quando o pergaminho abre
        nc = len(self.chars); k = prog * nc
        tmask = np.zeros((ph, pw), np.float32)
        if k > 0:
            ki = min(int(k), nc - 1)
            li, xf, _, _ = self.chars[ki]
            nl = len(self.linhas_y)
            for L, (y0, y1) in enumerate(self.linhas_y):
                # cada linha só na sua faixa (a de baixo não aparece antes da hora)
                y0 = y0 - 8 if L == 0 else y0
                y1 = y1 + 20 if L == nl - 1 else y1
                if L < li: tmask[y0:y1] = 1
                elif L == li:
                    ramp = np.clip((xf + 6 - np.arange(pw)) / 14, 0, 1)
                    tmask[y0:y1] = ramp[None, :]
            if k >= nc: tmask[:] = 1
        roi = f[Y:Y + ph, X:X + pw].astype(np.float32)
        sh = cv2.GaussianBlur(al, (0, 0), 10)
        sy, sx = 10, 8
        sha = np.zeros_like(al); sha[sy:, sx:] = sh[:-sy, :-sx]
        roi = roi * (1 - sha[..., None] * 0.45 * fade)
        a = (al * fade)[..., None]
        roi = roi * (1 - a) + self.pap_rgb * a
        ta = (self.txt_a * tmask * al * fade)[..., None]
        roi = roi * (1 - ta) + self.txt_rgb * ta
        f[Y:Y + ph, X:X + pw] = np.clip(roi, 0, 255).astype(np.uint8)
        # rolos nas pontas
        r = self.rolo; rh, rw = r.shape[:2]
        for xc in (X + xa, X + xa + vis):
            x0 = int(xc - rw / 2); y0 = Y - 13
            x1, y1 = min(x0 + rw, W), min(y0 + rh, H)
            if x0 < 0 or x1 <= x0: continue
            sub = r[:y1 - y0, :x1 - x0]; ra = sub[..., 3:] / 255 * fade
            f[y0:y1, x0:x1] = (f[y0:y1, x0:x1] * (1 - ra) + sub[..., :3] * ra).astype(np.uint8)

def carregar_frases():
    tr = json.load(open(os.path.join(PROJ, '..', 'audio', 'transcricao.json')))
    lst = []
    for ln in open(os.path.join(PROJ, 'frases.txt'), encoding='utf-8'):
        ln = ln.strip()
        if not ln or ln.startswith('#'): continue
        a, n, txt = ln.split('|', 2); a, n = int(a), int(n)
        i = min(range(len(tr)), key=lambda k: abs(tr[k]['start'] - a))
        segs = tr[i:i + n]
        s = segs[0]['words'][0]['s'] if segs[0].get('words') else segs[0]['start']
        e = segs[-1]['words'][-1]['e'] if segs[-1].get('words') else segs[-1]['end']
        lst.append((s, e, txt))
    lst.sort()
    return [Frase(s, e, txt, lst[j + 1][0] - 0.7 if j + 1 < len(lst) else None) for j, (s, e, txt) in enumerate(lst)]

def main():
    ini, fim, out = float(sys.argv[1]), float(sys.argv[2]), sys.argv[3]
    frases = carregar_frases()
    ff = subprocess.Popen(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'bgr24',
                           '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-', '-c:v', 'libx264', '-preset', 'medium',
                           '-crf', '19', '-pix_fmt', 'yuv420p', out], stdin=subprocess.PIPE)
    a, b = int(round(ini * FPS)), int(round(min(fim, FIM) * FPS))
    for fr in range(a, b):
        t = fr / FPS
        f = quadro_fundo(t).copy()
        for p in frases:
            if p.ativo(t): p.desenha(f, t)
        ff.stdin.write(f.tobytes())
        if fr % 900 == 0: print(out, f'{t:.0f}s', flush=True)
    ff.stdin.close(); ff.wait()

if __name__ == '__main__':
    main()
