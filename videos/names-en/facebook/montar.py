"""Vídeo próprio do Facebook (vertical com a imagem horizontal inteira no meio, ~1,5 min): imagens do Jefté, chamada no topo,
pergaminho com frases embaixo, trilha de época.

usage: python3 -I montar.py saida.mp4 [--quadros t1 t2 ...]
"""
import sys, os, subprocess
import cv2, numpy as np
from PIL import Image, ImageDraw, ImageFont
AQUI = os.path.dirname(os.path.abspath(__file__))
os.environ.setdefault('PROJ', '/home/user/Novo/videos/nomes/edicao')
os.environ.setdefault('MAO', '/home/user/Novo/videos/nomes/edicao/mao_lapis.png')
sys.path.insert(0, '/home/user/Novo/videos/jefte/edicao')
import render as R

FIM = 82.5
R.FIM = FIM
E2 = [(260, 407), (888, 337), (1316, 279), (719, 707), (1346, 696)]
R.SHOTS = [
    (0, 1, 'cena', 'in'),
    (5.8, 2, 'elem', [(x, y, t) for (x, y), t in zip(E2, [6.0, 7.6, 9.0, 10.0, 11.4])]),
    (13.8, 4, 'cena', 'in'), (21.6, 'j42', 'cena', 'in'),
    (24.6, 8, 'cena', 'in'), (30.4, 9, 'cena', 'in'), (34.9, 10, 'cena', 'in'),
    (40.8, 42, 'elem', [(280, 500, 41.0), (720, 450, 42.0), (1080, 430, 42.8), (1500, 450, 43.4)]),
    (47.7, 18, 'cena', 'in'), (53.6, 20, 'cena', 'in'), (55.5, 21, 'cena', 'in'),
    (60.2, 31, 'cena', 'in'), (64.6, 33, 'cena', 'in'),
    (69.8, 1, 'cena', 'out'), (73.4, 38, 'cena', 'in'), (78.9, 43, 'cena', 'in'),
]

FRASES_TXT = [
    (0.0, 5.5, "The Taliban began erasing women's *names*."),
    (6.0, 9.6, 'Only one word: "*lady*."'),
    (11.4, 13.5, 'On paper, she became *no one*.'),
    (18.5, 21.4, "A woman's word was worth *nothing* in court."),
    (21.8, 24.2, 'God does the exact *opposite*.'),
    (24.8, 28.0, 'Hagar: a slave, pregnant, alone in the *desert*.'),
    (30.5, 34.8, 'The angel called her by *name*.'),
    (39.0, 40.5, 'You are the God who *sees* me.'),
    (43.4, 44.8, '*Like* this video now.'),
    (49.0, 53.4, '12 years called *unclean*.'),
    (55.6, 59.9, 'Jesus stopped the crowd and said: *Daughter*.'),
    (64.8, 69.5, 'She knew him when he said her name: *Mary*.'),
    (70.0, 71.9, 'Men erase *names*.'),
    (73.6, 75.9, 'I have called you by your name. You are *mine*.'),
    (76.3, 78.6, 'I have engraved you on the palms of my *hands*.'),
    (79.1, 81.8, 'Follow *Bible Nights*.'),
]
R.MAXW = 880
FRASES = [R.Frase(s, e, t, FRASES_TXT[j + 1][0] - 0.7 if j + 1 < len(FRASES_TXT) else None)
          for j, (s, e, t) in enumerate(FRASES_TXT)]

# chamada no topo: (início, parte branca, parte amarela)
TOPO = [
    (0.0, 'THE TALIBAN ERASED', 'THEIR NAMES'),
    (21.6, 'GOD DID', 'THE OPPOSITE'),
    (40.8, 'LIKE IF YOU', 'BELIEVE THIS'),
    (47.7, 'JESUS CALLED HER', 'DAUGHTER'),
    (60.2, 'HE SPOKE', 'HER NAME'),
    (69.8, 'GOD KNOWS', 'YOUR NAME'),
    (78.9, 'FOLLOW', 'BIBLE NIGHTS'),
]
FONTES = os.path.join(AQUI, '..', '..', 'novo-video', 'teste', 'fontes')
ANTON = ImageFont.truetype(os.path.join(FONTES, 'anton.ttf'), 100)
CINZEL = ImageFont.truetype(os.path.join(FONTES, 'cinzel.ttf'), 44)
try: CINZEL.set_variation_by_axes([700])
except Exception: pass
W, H, FPS = 1080, 1920, 30          # vídeo vertical
IW, IH = 1080, 608                  # imagem horizontal inteira, sem cortar
IY = 640                            # topo da imagem
TH = IY - 20                        # altura da área de texto de cima

def camada(branco, amarelo):
    im = Image.new('RGBA', (W, TH), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.text((W / 2, 120), 'BIBLE NIGHTS', font=CINZEL, fill=(232, 196, 120, 255), anchor='mm')
    d.text((W / 2, 330), branco, font=ANTON, fill=(255, 255, 255, 255), anchor='mm', stroke_width=7, stroke_fill=(0, 0, 0, 255))
    d.text((W / 2, 470), amarelo, font=ANTON, fill=(255, 214, 0, 255), anchor='mm', stroke_width=7, stroke_fill=(0, 0, 0, 255))
    a = np.array(im).astype(np.float32)
    return a[..., [2, 1, 0]], a[..., 3:] / 255
CAMADAS = [camada(b, a) for _, b, a in TOPO]
R.Y_TOPO = IY + IH + 45

def quadro(t):
    f = R.quadro_fundo(t)
    bg = cv2.resize(f, (int(H * 16 / 9), H)); x0 = (bg.shape[1] - W) // 2
    bg = cv2.GaussianBlur(bg[:, x0:x0 + W], (0, 0), 30).astype(np.float32) * 0.4
    im = cv2.resize(f, (IW, IH), interpolation=cv2.INTER_AREA).astype(np.float32)
    sh = np.zeros((H, W), np.float32); sh[IY + 10:IY + IH + 18] = 1
    sh = cv2.GaussianBlur(sh, (0, 0), 16)[..., None] * 0.6
    c = bg * (1 - sh); c[IY:IY + IH] = im
    i = max(k for k, (s, _, _) in enumerate(TOPO) if s <= t)
    rgb, a = CAMADAS[i]
    a = a * (R.ease((t - TOPO[i][0]) / 0.35) if i > 0 else 1.0)
    c[:TH] = c[:TH] * (1 - a) + rgb * a
    c = np.clip(c, 0, 255).astype(np.uint8)
    R.W, R.H = W, H
    for p in FRASES:
        if p.ativo(t): p.desenha(c, t)
    R.W, R.H = 1920, 1080
    return c

def main():
    out = sys.argv[1]
    if len(sys.argv) > 2 and sys.argv[2] == '--quadros':
        for t in map(float, sys.argv[3:]): cv2.imwrite(out.replace('.jpg', f'_{t:.0f}.jpg'), quadro(t))
        return
    tmp = out.replace('.mp4', '_v.mp4')
    ff = subprocess.Popen(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'bgr24',
                           '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-', '-c:v', 'libx264', '-preset', 'medium',
                           '-crf', '21', '-pix_fmt', 'yuv420p', tmp], stdin=subprocess.PIPE)
    for fr in range(int(FIM * FPS)):
        ff.stdin.write(quadro(fr / FPS).tobytes())
    ff.stdin.close(); ff.wait()
    au = os.path.join(AQUI, '..', 'audio')
    fil = ('[0:a]aresample=48000,highpass=f=70,acompressor=threshold=-20dB:ratio=2.5:makeup=2,'
           'loudnorm=I=-15:TP=-2,pan=stereo|c0=c0|c1=c0[v];'
           f'[1:a]aresample=48000,loudnorm=I=-26:TP=-8,afade=t=in:d=1.5,afade=t=out:st={FIM - 2.5}:d=2.5[m];'
           f'[v][m]amix=inputs=2:normalize=0:duration=longest,atrim=0:{FIM},loudnorm=I=-14:TP=-1.5[o]')
    subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-i', os.path.join(AQUI, 'narracao.mp3'),
                    '-ss', '300', '-t', str(FIM + 1), '-i', '/home/user/Novo/videos/nomes/audio/trilha.wav', '-i', tmp,
                    '-filter_complex', fil, '-map', '2:v', '-map', '[o]', '-c:v', 'copy', '-c:a', 'aac',
                    '-b:a', '160k', '-movflags', '+faststart', out], check=True)
    os.remove(tmp); print(out)

if __name__ == '__main__':
    main()
