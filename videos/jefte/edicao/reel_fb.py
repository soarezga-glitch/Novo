"""Reel vertical (~1,5 min) do Jefté para o Facebook.

usage: python3 -I reel_fb.py saida_video.mp4      (o áudio é montado em seguida pelo próprio script)
"""
import sys, os, json, subprocess
import cv2, numpy as np
from PIL import Image, ImageDraw, ImageFont
AQUI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, AQUI)
import render as R

VW, VH, FPS = 1080, 1920, 30
GAP = 0.4
# trechos da narração (início, fim em s) e chamada no topo
TRECHOS = [
    (0.0, 45.5, ['A PROMESSA MAIS', 'TRISTE DA BÍBLIA']),
    (600.1, 617.9, ['ELE FEZ UM VOTO', 'QUE DEUS NÃO PEDIU']),
    (830.0, 854.2, ['MAS EXISTIA', 'UMA SAÍDA...']),
]
# imagens próprias do último trecho (no vídeo longo ali aparecem os elementos)
TROCA = {2: [(830.0, 5, 'in'), (843.0, 33, 'in')]}

ini_r = []; t = 0.0
for a, b, _ in TRECHOS:
    ini_r.append(t); t += (b - a) + GAP
DUR = t - GAP

cenas = {}
def fundo_abs(k, ta):
    if k in TROCA:
        lst = TROCA[k]
        i = max(j for j, (s, _, _) in enumerate(lst) if s <= ta) if ta >= lst[0][0] else 0
        key = (k, i)
        if key not in cenas:
            s, n, cam = lst[i]; e = lst[i + 1][0] if i + 1 < len(lst) else TRECHOS[k][1] + 1
            cenas[key] = R.Cena(n, cam, s, e)
        f = cenas[key].frame(ta)
        if i + 1 < len(lst) and ta > lst[i + 1][0] - 0.4:
            key2 = (k, i + 1)
            if key2 not in cenas:
                s, n, cam = lst[i + 1]; cenas[key2] = R.Cena(n, cam, s, TRECHOS[k][1] + 1)
            a = R.ease((ta - (lst[i + 1][0] - 0.4)) / 0.8)
            f = cv2.addWeighted(f, 1 - a, cenas[key2].frame(ta), a, 0)
        return f
    return R.quadro_fundo(ta)

def fundo(tr):
    for k in range(len(TRECHOS)):
        a, b, _ = TRECHOS[k]; s = ini_r[k]; e = s + (b - a)
        if tr < e or k == len(TRECHOS) - 1:
            return fundo_abs(k, a + min(tr - s, b - a)), k
        if tr < e + GAP:  # transição entre trechos
            a2 = TRECHOS[k + 1][0]
            x = R.ease((tr - e) / GAP)
            return cv2.addWeighted(fundo_abs(k, b), 1 - x, fundo_abs(k + 1, a2), x, 0), k + 1

# fontes
FONTES = os.path.join(AQUI, '..', '..', 'novo-video', 'teste', 'fontes')
ANTON = ImageFont.truetype(os.path.join(FONTES, 'anton.ttf'), 104)
CINZEL = ImageFont.truetype(os.path.join(FONTES, 'cinzel.ttf'), 46)
try: CINZEL.set_variation_by_axes([700])
except Exception: pass

def camada_texto(linhas, cor2):
    im = Image.new('RGBA', (VW, 470), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.text((VW / 2, 40), 'NOITES BÍBLICAS', font=CINZEL, fill=(232, 196, 120, 255), anchor='mm')
    y = 175
    for i, l in enumerate(linhas):
        d.text((VW / 2, y), l, font=ANTON, fill=((255, 255, 255, 255) if i == 0 else cor2),
               anchor='mm', stroke_width=7, stroke_fill=(0, 0, 0, 255))
        y += 130
    a = np.array(im).astype(np.float32)
    return a[..., [2, 1, 0]], a[..., 3:] / 255

TOPOS = [camada_texto(l, (255, 214, 0, 255)) for _, _, l in TRECHOS]
FIM_TXT = camada_texto(['SIGA A PÁGINA', 'PARA MAIS HISTÓRIAS'], (255, 214, 0, 255))

# frases do pergaminho que cabem nos trechos, com o tempo remapeado
R.MAXW = 900
tr_json = json.load(open(os.path.join(AQUI, '..', 'audio', 'transcricao.json')))
brutas = []
for ln in open(os.path.join(AQUI, 'frases.txt'), encoding='utf-8'):
    ln = ln.strip()
    if not ln or ln.startswith('#'): continue
    a0, n, txt = ln.split('|', 2); a0, n = int(a0), int(n)
    i = min(range(len(tr_json)), key=lambda k: abs(tr_json[k]['start'] - a0))
    segs = tr_json[i:i + n]
    s, e = segs[0]['words'][0]['s'], segs[-1]['words'][-1]['e']
    for k, (a, b, _) in enumerate(TRECHOS):
        if a <= s and e <= b + 0.3:
            brutas.append((ini_r[k] + s - a, ini_r[k] + e - a, txt))
brutas.sort()
FRASES = [R.Frase(s, e, txt, brutas[j + 1][0] - 0.7 if j + 1 < len(brutas) else None) for j, (s, e, txt) in enumerate(brutas)]
R.Y_TOPO = 1330

IMG_Y, IMG_H = 520, 780
def quadro(tr):
    f, k = fundo(tr)
    bg = cv2.resize(f, (int(VH * 16 / 9), VH))
    x0 = (bg.shape[1] - VW) // 2
    bg = cv2.GaussianBlur(bg[:, x0:x0 + VW], (0, 0), 28)
    canvas = (bg.astype(np.float32) * 0.42).astype(np.uint8)
    w = int(IMG_H * 16 / 9); im = cv2.resize(f, (w, IMG_H), interpolation=cv2.INTER_AREA)
    xc = (w - VW) // 2
    canvas[IMG_Y:IMG_Y + IMG_H] = im[:, xc:xc + VW]
    # texto do topo
    rgb, a = FIM_TXT if tr > DUR - 3.5 else TOPOS[k]
    roi = canvas[0:470].astype(np.float32)
    canvas[0:470] = (roi * (1 - a) + rgb * a).astype(np.uint8)
    R.W, R.H = VW, VH
    for p in FRASES:
        if p.ativo(tr): p.desenha(canvas, tr)
    R.W, R.H = 1920, 1080
    return canvas

def main():
    out = sys.argv[1]
    if len(sys.argv) > 2 and sys.argv[2] == '--quadros':
        for t in map(float, sys.argv[3:]): cv2.imwrite(out.replace('.jpg', f'_{t:.0f}.jpg'), quadro(t))
        return
    tmp = out.replace('.mp4', '_v.mp4')
    ff = subprocess.Popen(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'bgr24',
                           '-s', f'{VW}x{VH}', '-r', str(FPS), '-i', '-', '-c:v', 'libx264', '-preset', 'medium',
                           '-crf', '21', '-pix_fmt', 'yuv420p', tmp], stdin=subprocess.PIPE)
    for fr in range(int(DUR * FPS)):
        ff.stdin.write(quadro(fr / FPS).tobytes())
    ff.stdin.close(); ff.wait()
    # áudio: trechos da narração com fades curtos + trilha por baixo
    au = os.path.join(AQUI, '..', 'audio')
    ins, fil = [], []
    for k, (a, b, _) in enumerate(TRECHOS):
        ins += ['-ss', str(a), '-t', str(b - a), '-i', os.path.join(au, 'narracao.mp3')]
        fil.append(f'[{k}:a]aresample=48000,pan=stereo|c0=c0|c1=c0,afade=t=in:d=0.08,afade=t=out:st={b - a - 0.15}:d=0.15,adelay={int(ini_r[k] * 1000)}|{int(ini_r[k] * 1000)}[n{k}]')
    nT = len(TRECHOS)
    ins += ['-ss', '300', '-t', str(DUR + 1), '-i', os.path.join(au, 'trilha.wav')]
    fil.append(''.join(f'[n{k}]' for k in range(nT)) + f'amix=inputs={nT}:normalize=0,highpass=f=70,acompressor=threshold=-20dB:ratio=2.5:makeup=2,loudnorm=I=-15:TP=-2[v]')
    fil.append(f'[{nT}:a]aresample=48000,loudnorm=I=-28:TP=-8,afade=t=out:st={DUR - 2}:d=2[m]')
    fil.append('[v][m]amix=inputs=2:normalize=0:duration=longest,atrim=0:' + f'{DUR:.2f}' + ',loudnorm=I=-14:TP=-1.5[o]')
    subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', *ins, '-i', tmp, '-filter_complex', ';'.join(fil),
                    '-map', f'{nT + 1}:v', '-map', '[o]', '-c:v', 'copy', '-c:a', 'aac', '-b:a', '160k',
                    '-shortest', '-movflags', '+faststart', out], check=True)
    os.remove(tmp)
    print(out, f'{DUR:.1f}s')

if __name__ == '__main__':
    main()
