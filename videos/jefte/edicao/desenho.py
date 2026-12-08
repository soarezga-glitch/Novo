"""Mão desenhando: vinhetas (div) e elementos (elem) desenhados um de cada vez por uma mão
com lápis (esboço a traço, depois a cor entra). Sem estado: o quadro de qualquer instante
é calculado direto, então dá para renderizar em partes paralelas.
"""
import os
import cv2, numpy as np
from scipy import ndimage
import render as R

W, H, FPS, CELL = R.W, R.H, R.FPS, 16
MAO = None          # caminho da imagem da mão (PNG com transparência)
_mao = {}

def carregar_mao():
    if 'img' in _mao: return _mao
    hand = cv2.imread(MAO, cv2.IMREAD_UNCHANGED)
    a = hand[..., 3].astype(np.float32)
    ys, xs = np.where(a > 128)
    i = int(np.argmax(ys - xs)); tx, ty = xs[i], ys[i]        # ponta do lápis (embaixo à esquerda)
    right = np.where(a.max(axis=0) > 128)[0].max(); fade = int(hand.shape[1] * 0.2)
    ramp = np.ones(hand.shape[1], np.float32)
    ramp[right - fade:right + 1] = np.linspace(1, 0, fade + 1) ** 1.5
    a *= ramp[None, :]
    S = 900 / hand.shape[1]
    hand = cv2.resize(np.dstack([hand[..., :3], a.astype(np.uint8)]), None, fx=S, fy=S, interpolation=cv2.INTER_AREA)
    _mao.update(img=hand[..., :3].astype(np.float32), a=hand[..., 3:].astype(np.float32) / 255,
                sh=cv2.GaussianBlur(hand[..., 3], (0, 0), 14).astype(np.float32)[..., None] / 255 * 0.28,
                tip=np.array([tx * S, ty * S]))
    return _mao

def _blend(dst, src, al, x, y):
    hh, ww = al.shape[:2]
    x0, y0, x1, y1 = max(x, 0), max(y, 0), min(x + ww, W), min(y + hh, H)
    if x1 <= x0 or y1 <= y0: return
    sx0, sy0 = x0 - x, y0 - y
    sa = al[sy0:sy0 + y1 - y0, sx0:sx0 + x1 - x0]
    s = src if np.isscalar(src) else src[sy0:sy0 + y1 - y0, sx0:sx0 + x1 - x0]
    dst[y0:y1, x0:x1] = dst[y0:y1, x0:x1] * (1 - sa) + s * sa

def desenhar_mao(f, p):
    if p is None: return
    m = carregar_mao()
    x, y = int(p[0] - m['tip'][0]), int(p[1] - m['tip'][1])
    _blend(f, 0.0, m['sh'], x + 22, y + 26); _blend(f, m['img'], m['a'], x, y)

def cor_papel(img):
    lab = cv2.cvtColor(img, cv2.COLOR_BGR2LAB).astype(np.float32)
    L = lab[..., 0]
    return lab, np.median(lab[L > np.percentile(L, 60)], axis=0)

def paineis(img, m=40):
    """Acha as 3 vinhetas pelas faixas de papel em branco entre elas."""
    lab, pap = cor_papel(img)
    d = np.sqrt(((lab - pap) ** 2 * [1, 2, 2]).sum(-1))
    conteudo = (d > 35).astype(np.float32)
    meio = conteudo[int(H * 0.08):int(H * 0.92)]
    col = cv2.blur(meio.mean(0)[None, :], (7, 1))[0]
    cortes = []
    for alvo in (W / 3, 2 * W / 3):
        a0, a1 = int(alvo - W * 0.12), int(alvo + W * 0.12)
        xs_ = np.arange(a0, a1)
        score = col[a0:a1] + 0.35 * np.abs(xs_ - alvo) / (W * 0.12)
        cortes.append(int(xs_[np.argmin(score)]))   # a faixa de papel em branco é o vale
    xs = [m, cortes[0], cortes[1], W - m]
    regs = []
    for i in range(3):
        x0, x1 = xs[i], xs[i + 1]
        lin = conteudo[:, x0:x1].mean(1)
        ys = np.where(lin > 0.3)[0]
        y0, y1 = (ys.min(), ys.max()) if len(ys) else (m, H - m)
        mk = np.zeros((H, W), bool); mk[max(y0 - 6, m):min(y1 + 6, H - m), x0 + 2:x1 - 2] = True
        regs.append(mk)
    return regs

def elementos(img, pontos, m=42):
    """Uma máscara por objeto, sem pedaço de um objeto entrar no outro."""
    lab, pap = cor_papel(img)
    d = cv2.GaussianBlur(np.sqrt(((lab - pap) ** 2 * [1, 2, 2]).sum(-1)), (0, 0), 2)
    borda = np.zeros((H, W), bool); borda[m:-m, m:-m] = True
    firme = (d > 24) & borda
    firme = cv2.morphologyEx(firme.astype(np.uint8), cv2.MORPH_CLOSE, np.ones((9, 9), np.uint8))
    n, comp, st, _ = cv2.connectedComponentsWithStats(firme)
    seeds = np.zeros((H, W), np.int32)
    for c in range(1, n):
        if st[c, 4] < 1500: continue
        ys, xs = np.where(comp == c)
        dist = [np.min((xs - x) ** 2 + (ys - y) ** 2) for x, y in pontos]
        seeds[comp == c] = int(np.argmin(dist)) + 1
    # área solta em volta (sombras, partes claras): vai para o objeto mais próximo
    borda2 = np.zeros((H, W), bool); borda2[12:-12, 12:-12] = True
    solto = cv2.morphologyEx(((d > 16) & borda).astype(np.uint8), cv2.MORPH_OPEN, np.ones((7, 7), np.uint8))
    largo = cv2.dilate(solto, np.ones((15, 15), np.uint8)) | cv2.dilate((seeds > 0).astype(np.uint8), np.ones((61, 61), np.uint8))
    _, idx = ndimage.distance_transform_edt(seeds == 0, return_indices=True)
    near = seeds[idx[0], idx[1]]
    regs = []
    for i in range(len(pontos)):
        regs.append((near == i + 1) & (largo > 0) & borda2)
    return regs

class Desenha:
    def __init__(self, n, tipo, op, t0, t1, img=None):
        img = R.carregar(n) if img is None else img
        self.t0, self.t1 = t0, t1
        self.col = img.astype(np.float32)
        if tipo == 'div':
            if n in R.CORTES and R.CORTES[n][0] == 'p':   # divisões inclinadas: (x_topo, x_base) no espaço 1672
                c = R.CORTES[n]
                yy_, xx_ = np.mgrid[0:H, 0:W]
                f = yy_ / (H - 1)
                d1 = (c[1][0] + (c[1][1] - c[1][0]) * f) * R.S
                d2 = (c[2][0] + (c[2][1] - c[2][0]) * f) * R.S
                borda = (yy_ > 30) & (yy_ < H - 30) & (xx_ > 30) & (xx_ < W - 30)
                masks = [borda & (xx_ < d1 - 4), borda & (xx_ > d1 + 4) & (xx_ < d2 - 4), borda & (xx_ > d2 + 4)]
            elif n in R.CORTES and R.CORTES[n][0] == 'h':   # vinhetas empilhadas (linhas), y no espaço 941
                c = R.CORTES[n]; ys = [30, int(c[1] * R.S), int(c[2] * R.S), H - 30]
                masks = []
                for i in range(3):
                    mk = np.zeros((H, W), bool); mk[ys[i] + 3:ys[i + 1] - 3, 30:W - 30] = True; masks.append(mk)
            elif n in R.CORTES:   # cortes manuais (x no espaço 1672) quando a detecção erra
                c = R.CORTES[n]; xs = [0, int(c[0] * R.S), int(c[1] * R.S), W]   # até a borda: a pintura vai até o fim do quadro
                masks = []
                for i in range(3):
                    mk = np.zeros((H, W), bool); mk[0:H, xs[i] + (3 if i else 0):xs[i + 1] - (3 if i < 2 else 0)] = True; masks.append(mk)
            else:
                masks = paineis(img)
            tempos = list(op)
        else:
            pts = [(x * R.S, y * R.S) for x, y, _ in op]; tempos = [t for _, _, t in op]
            masks = elementos(img, pts)
        obj = np.zeros((H, W), np.uint8)
        for mk in masks: obj |= mk.astype(np.uint8)
        if tipo == 'div':
            # vinhetas grandes: papel liso (sem borrão da pintura por baixo)
            # cor do papel: as faixas em branco entre as vinhetas
            cols = []
            if n in R.CORTES and R.CORTES[n][0] in ('h', 'p'):
                masks_v = []   # sem colunas retas de papel; usa papel creme
            else:
                masks_v = masks[1:]
            for mk in masks_v:
                x0 = int(np.where(mk.any(0))[0].min())
                cols.append(img[60:H - 60, max(x0 - 6, 0):x0].reshape(-1, 3))
            if cols:
                fora = np.concatenate(cols).astype(np.float32)
                Lf = fora.sum(1)
                pap = np.median(fora[Lf >= np.percentile(Lf, 50)], axis=0)
            else:
                pap = np.array([196, 226, 242], np.float32)   # creme (BGR)
            rn = np.random.default_rng(1)
            tex = cv2.GaussianBlur(rn.normal(0, 1, (H, W)).astype(np.float32), (0, 0), 20) * 6 + \
                  cv2.GaussianBlur(rn.normal(0, 1, (H, W)).astype(np.float32), (0, 0), 1.2) * 3
            liso = pap[None, None, :] + tex[..., None]
            o = cv2.GaussianBlur(obj.astype(np.float32), (0, 0), 4)[..., None]
            self.base = img.astype(np.float32) * (1 - o) + liso * o
        else:
            self.base = R.papel_limpo(img, obj)
        # esboço a traço (lápis) sobre o papel
        g = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY).astype(np.float32)
        dodge = np.clip(g / (cv2.GaussianBlur(g, (0, 0), 8) + 1) * 255, 0, 255)
        sk = np.clip((dodge - 150) / 105, 0, 1) ** 1.6
        sk[g < 80] = 0; sk[sk > 0.9] = 1.0
        INK = np.array([40, 45, 55], np.float32)
        self.sketch = sk[..., None] * self.base + (1 - sk[..., None]) * INK
        tinta = sk < 0.78
        yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
        rng = np.random.default_rng(sum(map(ord, str(n))))
        blob = cv2.GaussianBlur(rng.random((H, W)).astype(np.float32), (0, 0), 40)
        blob = (blob - blob.min()) / (blob.max() - blob.min())
        TS = np.full((H, W), 1e9, np.float32); TC = np.full((H, W), 1e9, np.float32)
        DC = np.ones((H, W), np.float32); FIELD = np.zeros((H, W), np.float32)
        ordem = sorted(range(len(masks)), key=lambda i: tempos[i])
        # todos os objetos/vinhetas precisam terminar antes da cena acabar
        LIM = t1 - 0.8; MIN = 2.6
        ts = [tempos[i] for i in ordem]
        if ts and ts[-1] > LIM - MIN:
            a0 = min(ts[0], LIM - MIN * len(ts)); a0 = max(a0, t0 - 0.2)
            passo = (LIM - MIN - a0) / max(1, len(ts) - 1)
            novo = [min(ts[k], a0 + k * passo) for k in range(len(ts))]
            for k in range(1, len(novo)): novo[k] = max(novo[k], novo[k - 1] + min(MIN, passo))
            tempos = list(tempos)
            for k, i in enumerate(ordem): tempos[i] = novo[k]
        self.fases = []   # (t_ini, t_fim_esboço, t_fim_cor, células, centro)
        for j, i in enumerate(ordem):
            mk = masks[i]
            if not mk.any(): continue
            tr = tempos[i]
            prox = tempos[ordem[j + 1]] if j + 1 < len(ordem) else LIM
            win = max(1.6, prox - tr)
            t_sk = float(np.clip(win * 0.5, 1.0, 4.0)); t_col = float(np.clip(win * 0.2, 0.6, 1.5))
            sobra = win - 0.45
            if t_sk + t_col > sobra:
                f = sobra / (t_sk + t_col); t_sk *= f; t_col *= f
            ys, xs = np.where(mk)
            cy0, cx0 = ys.min() // CELL, xs.min() // CELL
            cy1, cx1 = ys.max() // CELL, xs.max() // CELL
            cells = []
            for cy in range(cy0, cy1 + 1):
                for cx in range(cx0, cx1 + 1):
                    sl = (slice(cy * CELL, cy * CELL + CELL), slice(cx * CELL, cx * CELL + CELL))
                    if (tinta[sl] & mk[sl]).any(): cells.append((cx, cy))
            if not cells: continue
            pts = np.array(cells, np.float32)
            start = (pts[:, 0].mean(), pts[:, 1].min() + (pts[:, 1].max() - pts[:, 1].min()) * 0.3)
            cells = self._nn(cells, start)
            ta = tr + 0.45
            for k, (cx, cy) in enumerate(cells):
                sl = (slice(cy * CELL, cy * CELL + CELL), slice(cx * CELL, cx * CELL + CELL))
                TS[sl] = np.where(mk[sl], ta + k / len(cells) * t_sk, TS[sl])
            tc = ta + t_sk
            cxm, cym = xs.mean(), ys.mean()
            dd = np.sqrt((xx - cxm) ** 2 + (yy - cym) ** 2); dd = dd / dd[mk].max()
            FIELD[mk] = (dd * 0.7 + blob * 0.3)[mk]; TC[mk] = tc; DC[mk] = t_col
            self.fases.append((tr, tc, tc + t_col, cells, (cxm, cym), ta, t_sk))
        self.TS, self.TC, self.DC, self.FIELD = TS, TC, DC, FIELD
        self.fim = max(f[2] for f in self.fases) + 0.1 if self.fases else t0
        self.tipo = tipo
        self._precalcular()

    @staticmethod
    def _nn(cells, start):
        pts = np.array(cells, np.float32); left = np.ones(len(pts), bool)
        cur = np.array(start, np.float32); order = []
        for _ in range(len(pts)):
            d = np.abs(pts[:, 0] - cur[0]) + np.abs(pts[:, 1] - cur[1]); d[~left] = 1e9
            i = int(np.argmin(d)); order.append(cells[i]); left[i] = False; cur = pts[i]
        return order

    def _precalcular(self):
        n_fr = int((self.t1 - self.t0 + 2 * R.XF) * FPS) + 2
        FORA = np.array([W + 300.0, H + 200.0])
        rng = np.random.default_rng(5)
        tip = None; cam = np.array([W / 2, H / 2, 1.0])
        zoom = 1.12 if self.tipo == 'div' else 1.07
        self.maos, self.cams = [], []
        for k in range(n_fr):
            t = self.t0 - R.XF + k / FPS
            alvo_cam = np.array([W / 2, H / 2, 1.0]); alvo = None
            for (tr, tc, tf, cells, cen, ta, t_sk) in self.fases:
                if tr <= t < tf + 2.5:
                    alvo_cam = np.array([cen[0], cen[1], zoom])
                if tr <= t < ta:
                    c0 = cells[0]; p0 = np.array([c0[0] * CELL + 8, c0[1] * CELL + 8], float)
                    st = FORA if tip is None else tip
                    e = R.ease((t - tr) / 0.45); alvo = st + (p0 - st) * e
                elif ta <= t < tc:
                    i = min(int((t - ta) / t_sk * len(cells)), len(cells) - 1)
                    cx, cy = cells[i]
                    p = np.array([cx * CELL + 8, cy * CELL + 8], float) + rng.normal(0, 3, 2)
                    alvo = p if tip is None else tip * 0.35 + p * 0.65
                elif tc <= t < tc + 0.9 and tip is not None:
                    e = R.ease((t - tc) / 0.9); alvo = tip + (FORA - tip) * e
            tip = alvo if alvo is not None and not (alvo[0] > W + 250) else (alvo if alvo is not None else None)
            if alvo is None: tip = None
            self.maos.append(None if tip is None else tip.copy())
            cam = cam + (alvo_cam - cam) * 0.035
            self.cams.append(cam.copy())

    def frame(self, t):
        k = min(max(int(round((t - self.t0 + R.XF) * FPS)), 0), len(self.cams) - 1)
        if t >= self.fim:
            f = self.col.copy()
        else:
            s = (t >= self.TS)[..., None]
            f = np.where(s, self.sketch, self.base)
            m = np.clip(((t - self.TC) / self.DC * 1.25 - self.FIELD) / 0.18, 0, 1)
            m = (m * m * (3 - 2 * m))[..., None]
            f = f * (1 - m) + self.col * m
        desenhar_mao(f, self.maos[k])
        cx, cy, z = self.cams[k]
        return R.warp(np.clip(f, 0, 255).astype(np.uint8), cx, cy, z)
