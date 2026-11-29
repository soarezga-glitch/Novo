"""Monta o vídeo do dízimo: clipes e fotos do Pixabay animados + cartões + narração + trilha.

Aceita vídeo (midia/norm/<chave>.mp4, ou midia/norm_v/ no formato vertical) e foto (midia/<chave>.jpg).

uso:
  python3 -I render.py preview INI FIM          -> render/preview.mp4 (trecho, metade do tamanho)
  python3 -I render.py parte INI FIM NOME.mp4   -> render/NOME.mp4 (1920x1080, sem áudio; rodar em paralelo)
  python3 -I render.py final                    -> junta as partes + narração + trilha
  CENAS=cenas_curto ... (mesmos comandos)      -> Reel vertical
"""
import os, sys, subprocess, math
import numpy as np, cv2

AQUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, AQUI)
import importlib
M = importlib.import_module(os.environ.get('CENAS', 'cenas'))   # CENAS=cenas_curto para o Reel vertical
CENAS, FIM, FOCO = M.CENAS, M.FIM, getattr(M, 'FOCO', {})
SOBREPOR = getattr(M, 'sobrepor', None)     # legenda/textos desenhados por cima (opcional)
ABRE = getattr(M, 'ABRE', 1.5)              # duração do fade de entrada

W, H = getattr(M, 'TAMANHO', (1920, 1080))
FPS = 30
XF = 1.0            # duração do cruzamento entre imagens (s)
CARD_IN, CARD_OUT = 0.7, 0.6
rng = np.random.default_rng(10)
MID = os.path.join(AQUI, 'midia')


# ---------------------------------------------------------------- imagens
_v = np.arange(256, dtype=np.float32)
_LUT = np.stack([255 * np.clip(_v * g / 255, 0, 1) ** 1.08 for g in (0.90, 0.97, 1.04)], -1).astype(np.uint8)[:, None, :]


def tom_pintura(img):
    """um pouco menos saturado, puxado para o quente, sombras mais fundas (rápido: tudo em uint8)"""
    cinza = cv2.cvtColor(cv2.cvtColor(img, cv2.COLOR_BGR2GRAY), cv2.COLOR_GRAY2BGR)
    return cv2.LUT(cv2.addWeighted(img, 0.88, cinza, 0.12, 0), _LUT)


_cache = {}
def imagem(chave):
    if chave not in _cache:
        img = cv2.imread(os.path.join(MID, chave + '.jpg'), cv2.IMREAD_COLOR)
        if img is None:
            print('!! falta midia/' + chave, flush=True)
            img = np.full((H, W, 3), 12, np.uint8)
        img = tom_pintura(img)
        if len(_cache) > 6:
            _cache.pop(next(iter(_cache)))
        _cache[chave] = img
    return _cache[chave]


def ease(x):
    x = min(max(x, 0.0), 1.0)
    return 0.5 - 0.5 * math.cos(math.pi * x)


_fundos = {}
def fundo_desfocado(chave):
    """fundo para pintura em pé: a própria pintura ampliada, desfocada e escura + máscara de borda suave"""
    if chave not in _fundos:
        img = imagem(chave); ih, iw = img.shape[:2]
        s = max(W / iw, H / ih) * 1.1
        f = cv2.resize(img, (int(iw * s), int(ih * s)))
        y0, x0 = (f.shape[0] - H) // 2, (f.shape[1] - W) // 2
        f = f[y0:y0 + H, x0:x0 + W]
        f = cv2.GaussianBlur(cv2.resize(f, (W // 8, H // 8)), (0, 0), 3)
        f = cv2.resize(f, (W, H)).astype(np.float32) * 0.38
        m = np.zeros((ih, iw), np.float32)
        b = max(4, int(min(ih, iw) * 0.012))
        m[b:-b, b:-b] = 1
        m = cv2.GaussianBlur(m, (0, 0), b)
        if len(_fundos) > 4:
            _fundos.pop(next(iter(_fundos)))
        _fundos[chave] = (f, m)
    return _fundos[chave]


def quadro_imagem(chave, mov, p):
    """recorte animado da pintura no progresso p (0..1)"""
    img = imagem(chave)
    ih, iw = img.shape[:2]
    cobre = max(W / iw, H / ih)          # escala que cobre a tela
    alta = iw / ih < 1.15                 # pintura em pé: a câmera passeia pela faixa que importa
    e = ease(p)
    if alta:
        f0, f1 = FOCO.get(chave, (0.3, 0.45))[:2]
        if mov == 'cima':
            f0, f1 = f1, f0
        z0, z1 = {'in': (1.0, 1.10), 'out': (1.10, 1.0)}.get(mov, (1.04, 1.04))
        s = cobre * (z0 + (z1 - z0) * e)
        vis_h, vis_w = H / s, W / s
        cy = min(max(ih * (f0 + (f1 - f0) * e), vis_h / 2), ih - vis_h / 2)
        cx = iw / 2
    else:
        z0, z1 = {'in': (1.06, 1.20), 'out': (1.20, 1.06)}.get(mov, (1.14, 1.14))
        s = cobre * (z0 + (z1 - z0) * e)
        vw, vh = W / s, H / s
        mx, my = (iw - vw) / 2, (ih - vh) / 2
        dx = {'esq': (0.8, -0.8), 'dir': (-0.8, 0.8)}.get(mov, (0, 0))
        dy = {'cima': (0.7, -0.7), 'baixo': (-0.7, 0.7)}.get(mov, (0, -0.15 if mov == 'in' else 0))
        cx = iw / 2 + mx * (dx[0] + (dx[1] - dx[0]) * e)
        cy = ih / 2 + my * (dy[0] + (dy[1] - dy[0]) * e)
    M = np.array([[s, 0, W / 2 - s * cx], [0, s, H / 2 - s * cy]], np.float32)
    return cv2.warpAffine(img, M, (W, H), flags=cv2.INTER_LINEAR if s < 1.3 else cv2.INTER_CUBIC,
                          borderMode=cv2.BORDER_REFLECT)


# ---------------------------------------------------------------- clipes de vídeo
PASTA_NORM = os.path.join(MID, 'norm' if W >= H else 'norm_v')


def e_video(chave):
    return os.path.exists(os.path.join(PASTA_NORM, chave + '.mp4'))


class Clipe:
    """lê um clipe normalizado quadro a quadro; vai e volta (ping-pong) se a cena for mais longa que ele"""
    def __init__(self, chave):
        self.cap = cv2.VideoCapture(os.path.join(PASTA_NORM, chave + '.mp4'))
        self.n = max(1, int(self.cap.get(cv2.CAP_PROP_FRAME_COUNT)) - 2)
        self.pos, self.ultimo, self.cache = -1, None, None

    def quadro(self, i):
        per = 2 * self.n - 2 if self.n > 1 else 1
        i %= per
        if i >= self.n:
            i = per - i
        if i == self.ultimo:
            return self.cache
        if i != self.pos + 1:
            self.cap.set(cv2.CAP_PROP_POS_FRAMES, i)
        ok, q = self.cap.read()
        if not ok:
            q = self.cache if self.cache is not None else np.full((H, W, 3), 12, np.uint8)
        self.pos = self.ultimo = i
        self.cache = tom_pintura(q)
        return self.cache


_clipes = {}
def quadro_video(tm, t, p):
    """quadro do clipe no tempo t da tomada, com zoom/passeio leve por cima do movimento do próprio vídeo"""
    k = (tm['chave'], tm['ini'])
    if k not in _clipes:
        if len(_clipes) > 3:
            _clipes.pop(next(iter(_clipes)))
        _clipes[k] = Clipe(tm['chave'])
    c = _clipes[k]
    q = c.quadro(int(max(0.0, t - tm['ini'] + XF / 2 + tm['offset']) * FPS))
    mov, e = tm['mov'], ease(p)
    z0, z1 = {'in': (1.0, 1.08), 'out': (1.08, 1.0)}.get(mov, (1.06, 1.06))
    s = z0 + (z1 - z0) * e
    mx, my = (W - W / s) / 2, (H - H / s) / 2
    dx = {'esq': (0.8, -0.8), 'dir': (-0.8, 0.8)}.get(mov, (0, 0))
    dy = {'cima': (0.7, -0.7), 'baixo': (-0.7, 0.7)}.get(mov, (0, 0))
    cx = W / 2 + mx * (dx[0] + (dx[1] - dx[0]) * e)
    cy = H / 2 + my * (dy[0] + (dy[1] - dy[0]) * e)
    if abs(s - 1) < 1e-3 and cx == W / 2 and cy == H / 2:
        return q
    M = np.array([[s, 0, W / 2 - s * cx], [0, s, H / 2 - s * cy]], np.float32)
    return cv2.warpAffine(q, M, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)


# ---------------------------------------------------------------- tomadas
def montar_tomadas():
    """junta cenas seguidas com a mesma imagem numa só tomada (movimento contínuo)"""
    tomadas = []
    for i, (ini, chave, _card, mov) in enumerate(CENAS):
        fim = CENAS[i + 1][0] if i + 1 < len(CENAS) else FIM
        if tomadas and tomadas[-1]['chave'] == chave:
            tomadas[-1]['fim'] = fim
        else:
            tomadas.append({'chave': chave, 'mov': mov, 'ini': ini, 'fim': fim})
    # a mesma chave usada de novo continua de onde o clipe parou (não repete o mesmo pedaço)
    usado = {}
    for tm in tomadas:
        tm['offset'] = usado.get(tm['chave'], 0.0)
        usado[tm['chave']] = tm['offset'] + tm['fim'] - tm['ini'] + XF
    return tomadas


def montar_cartoes():
    cards = []
    for i, (ini, _c, card, _m) in enumerate(CENAS):
        if not card:
            continue
        fim = CENAS[i + 1][0] if i + 1 < len(CENAS) else FIM
        t = ini
        for parte in card.split('|'):
            nome, _, dur = parte.partition('@')
            f = min(t + float(dur), fim) if dur else fim
            cards.append({'nome': nome, 'ini': t + 0.15, 'fim': f - 0.1})
            t = f
    return cards


_cards = {}
def cartao(nome):
    if nome not in _cards:
        c = cv2.imread(os.path.join(AQUI, 'cartoes', nome + '.png'), cv2.IMREAD_UNCHANGED)
        rgb = c[..., :3].astype(np.float32); a = c[..., 3:4].astype(np.float32) / 255
        if len(_cards) > 3:
            _cards.pop(next(iter(_cards)))
        _cards[nome] = (rgb * a, a)
    return _cards[nome]


# ---------------------------------------------------------------- efeitos
yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
r = np.sqrt(((xx - W / 2) / (W / 2)) ** 2 + ((yy - H / 2) / (H / 2)) ** 2)
VINHETA = (1 - 0.55 * np.clip((r - 0.45) / 0.95, 0, 1) ** 1.6)[..., None]
GRAOS = [rng.normal(0, 5.0, (H, W, 1)).astype(np.float32) for _ in range(6)]
N_PO = 70
PO = {'x': rng.uniform(0, W, N_PO), 'y': rng.uniform(0, H, N_PO), 'vx': rng.uniform(-6, 6, N_PO),
      'vy': rng.uniform(-14, -3, N_PO), 'r': rng.uniform(1.0, 2.6, N_PO), 'a': rng.uniform(0.15, 0.5, N_PO),
      'f': rng.uniform(0.2, 0.7, N_PO), 'ph': rng.uniform(0, 6.28, N_PO)}


def poeira(t):
    camada = np.zeros((H // 2, W // 2), np.float32)
    x = (PO['x'] + PO['vx'] * t + 12 * np.sin(t * PO['f'] + PO['ph'])) % W
    y = (PO['y'] + PO['vy'] * t) % H
    for i in range(N_PO):
        brilho = PO['a'][i] * (0.6 + 0.4 * math.sin(t * PO['f'][i] * 2 + PO['ph'][i]))
        cv2.circle(camada, (int(x[i] / 2), int(y[i] / 2)), int(round(PO['r'][i])), brilho, -1, cv2.LINE_AA)
    camada = cv2.GaussianBlur(camada, (0, 0), 1.2)
    return cv2.resize(camada, (W, H))[..., None] * np.array([150, 205, 245], np.float32)


def chama(t):
    """oscilação lenta de luz de vela"""
    return 1 + 0.018 * math.sin(t * 1.7) + 0.012 * math.sin(t * 4.3 + 1) + 0.008 * math.sin(t * 9.1 + 2)


def desfoque(f):
    p = cv2.resize(f, (W // 8, H // 8), interpolation=cv2.INTER_AREA)
    p = cv2.GaussianBlur(p, (0, 0), 2.2)
    return cv2.resize(p, (W, H), interpolation=cv2.INTER_LINEAR)


# ---------------------------------------------------------------- quadro
def quadro(t, tomadas, cards):
    # fundo: tomada atual (+ cruzamento com a vizinha)
    camadas = []
    for tm in tomadas:
        a, b = tm['ini'] - XF / 2, tm['fim'] + XF / 2
        if a <= t < b:
            p = (t - a) / (b - a)
            peso = min(1.0, (t - a) / XF, (b - t) / XF) if tm['ini'] > 0 else min(1.0, (b - t) / XF)
            camadas.append((tm, p, max(0.0, peso)))
    if not camadas:
        f = np.zeros((H, W, 3), np.float32)
    else:
        f = None; soma = 0
        for tm, p, peso in camadas:
            q = (quadro_video(tm, t, p) if e_video(tm['chave']) else quadro_imagem(tm['chave'], tm['mov'], p)).astype(np.float32)
            f = q * peso if f is None else f + q * peso
            soma += peso
        f /= max(soma, 1e-6)
    # entrada do vídeo e saída
    abre = min(1.0, t / ABRE) if ABRE else 1.0; fecha = min(1.0, (FIM - t) / 2.5)
    # cartão ativo
    for c in cards:
        if c['ini'] - 0.01 <= t < c['fim'] + CARD_OUT:
            k = min(1.0, (t - c['ini']) / CARD_IN, (c['fim'] + CARD_OUT - t) / CARD_OUT)
            k = ease(max(k, 0.0))
            if k > 0:
                fundo = desfoque(f) * 0.42
                f = f * (1 - k) + fundo * k
                pm, a = cartao(c['nome'])
                dy = int(round((1 - k) * 18))
                if dy:
                    pm = np.roll(pm, dy, axis=0); a = np.roll(a, dy, axis=0)
                f = f * (1 - a * k) + pm * k
    f = f * VINHETA * chama(t)
    f += poeira(t)
    f += GRAOS[int(t * FPS) % len(GRAOS)]
    if SOBREPOR:
        f = SOBREPOR(t, f)
    f *= min(abre, fecha)
    return np.clip(f, 0, 255).astype(np.uint8)


def gerar(saida, t0, t1, escala=1.0, crf=19, preset='medium'):
    tomadas, cards = montar_tomadas(), montar_cartoes()
    ow, oh = int(W * escala), int(H * escala)
    cmd = ['ffmpeg', '-y', '-v', 'error', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', f'{ow}x{oh}', '-r', str(FPS),
           '-i', '-', '-c:v', 'libx264', '-preset', preset, '-crf', str(crf), '-pix_fmt', 'yuv420p', saida]
    pr = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    n0, n1 = int(t0 * FPS), int(t1 * FPS)
    for n in range(n0, n1):
        q = quadro(n / FPS, tomadas, cards)
        if escala != 1.0:
            q = cv2.resize(q, (ow, oh), interpolation=cv2.INTER_AREA)
        pr.stdin.write(q.tobytes())
        if (n - n0) % (FPS * 10) == 0:
            print(f'{n / FPS:7.1f}s / {t1:.0f}s', flush=True)
    pr.stdin.close(); pr.wait()


if __name__ == '__main__':
    os.makedirs(os.path.join(AQUI, 'render'), exist_ok=True)
    R = lambda n: os.path.join(AQUI, 'render', n)
    modo = sys.argv[1]
    if modo == 'preview':
        gerar(R('preview.mp4'), float(sys.argv[2]), float(sys.argv[3]), escala=0.5, crf=24, preset='veryfast')
    elif modo == 'parte':  # parte INI FIM NOME  (para renderizar em paralelo)
        gerar(R(sys.argv[4]), float(sys.argv[2]), float(sys.argv[3]))
    elif modo == 'final':
        pref = getattr(M, 'PREFIXO_PARTES', 'parte_')
        partes = sorted(p for p in os.listdir(R('')) if p.startswith(pref))
        open(R('lista.txt'), 'w').write(''.join(f"file '{p}'\n" for p in partes))
        subprocess.run(['ffmpeg', '-y', '-v', 'error', '-f', 'concat', '-safe', '0', '-i', R('lista.txt'), '-c', 'copy', R('video.mp4')], check=True)
        narr = getattr(M, 'NARRACAO', os.path.join(AQUI, 'audio', 'narracao.mp3'))
        vol_m = getattr(M, 'VOLUME_MUSICA', 0.14)
        nome = getattr(M, 'SAIDA', 'dizimo-final.mp4')
        subprocess.run(['ffmpeg', '-y', '-v', 'error', '-i', R('video.mp4'),
                        '-i', narr, '-i', getattr(M, 'MUSICA', os.path.join(AQUI, 'audio', 'musica.wav')),
                        '-filter_complex',
                        f'[1:a]aresample=48000,apad,volume=1.0[v];[2:a]aresample=48000,volume={vol_m}[m];'
                        '[v][m]amix=inputs=2:duration=shortest:normalize=0,alimiter=limit=0.95[a]',
                        '-map', '0:v', '-map', '[a]', '-c:v', 'copy', '-c:a', 'aac', '-b:a', '192k',
                        '-t', str(FIM), '-movflags', '+faststart', R(nome)], check=True)
        print('ok', R(nome))
