"""Vídeo próprio do Facebook (vertical com a imagem horizontal inteira no meio, ~1,5 min): imagens do Jefté, chamada no topo,
pergaminho com frases embaixo, trilha de época.

usage: python3 -I montar.py saida.mp4 [--quadros t1 t2 ...]
"""
import sys, os, subprocess
import cv2, numpy as np
from PIL import Image, ImageDraw, ImageFont
AQUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(AQUI, '..', 'edicao'))
import render as R

FIM = 99.0
R.FIM = FIM
R.SHOTS = [
    (0, 1, 'cena', 'in'), (3.5, 4, 'cena', 'in'), (10.3, 5, 'cena', 'out'), (15.0, 6, 'cena', 'in'),
    (17.2, 17, 'cena', 'dir'), (23.0, 14, 'cena', 'in'), (26.6, 19, 'cena', 'dir'), (31.0, 25, 'cena', 'in'),
    (37.0, 26, 'cena', 'dir'), (48.7, 30, 'cena', 'in'),
    (52.8, 31, 'elem', [(1220, 650, 53.0), (230, 300, 54.2), (760, 290, 55.4), (480, 710, 56.8), (1340, 160, 58.0)]),
    (60.2, 33, 'cena', 'in'),
    (67.2, 34, 'elem', [(330, 250, 67.4), (850, 230, 68.6), (1390, 260, 69.6), (430, 650, 71.2), (1140, 660, 72.4)]),
    (74.4, 7, 'cena', 'in'), (80.2, 10, 'cena', 'out'), (86.0, 40, 'cena', 'in'), (94.5, 42, 'cena', 'in'),
]

FRASES_TXT = [
    (0.0, 4.6, 'Um homem volta da guerra como *herói*.'),
    (5.2, 9.9, 'Quem sai pela porta é a sua *única* filha.'),
    (10.5, 14.6, 'Ele cai de joelhos e rasga a própria *roupa*.'),
    (15.2, 16.9, 'Esse homem se chamava *Jefté*.'),
    (17.3, 20.9, '*Rejeitado* pela família, expulso de casa.'),
    (21.4, 25.9, 'Cresceu longe de *Deus*.'),
    (31.1, 34.3, 'O *Espírito* do Senhor veio sobre Jefté.'),
    (37.2, 40.3, 'Uma promessa que Deus nunca *pediu*.'),
    (40.9, 48.1, 'A primeira coisa que sair da porta da minha casa será do *Senhor*.'),
    (48.9, 52.3, 'A primeira a sair pela porta foi a *filha*.'),
    (55.6, 57.0, '*Curta* este vídeo.'),
    (60.4, 63.2, 'Não tornarei *atrás*.'),
    (63.7, 66.5, 'Como se não existisse saída. Mas *existia*.'),
    (67.3, 73.8, 'A lei de Deus *proibia* oferecer filhos em sacrifício.'),
    (74.5, 77.9, 'Ele tentou comprar uma vitória dada de *graça*.'),
    (80.3, 82.0, 'Deus não precisa ser *comprado*.'),
    (82.7, 85.4, 'Ele não te prende a uma promessa feita no *desespero*.'),
    (86.1, 89.9, 'Deus entregou o seu Filho *único*.'),
    (94.7, 98.2, 'Siga a página *Noites Bíblicas*.'),
]
R.MAXW = 880
FRASES = [R.Frase(s, e, t, FRASES_TXT[j + 1][0] - 0.7 if j + 1 < len(FRASES_TXT) else None)
          for j, (s, e, t) in enumerate(FRASES_TXT)]

# chamada no topo: (início, parte branca, parte amarela)
TOPO = [
    (0.0, 'A PROMESSA MAIS', 'TRISTE DA BÍBLIA'),
    (17.2, 'O FILHO QUE', 'NINGUÉM QUIS'),
    (37.0, 'O VOTO QUE', 'DEUS NUNCA PEDIU'),
    (52.8, 'CURTA PARA SABER', 'O QUE ACONTECEU'),
    (60.2, 'MAS EXISTIA', 'UMA SAÍDA'),
    (80.2, 'DEUS NÃO PRECISA', 'SER COMPRADO'),
    (94.5, 'SIGA A PÁGINA', 'NOITES BÍBLICAS'),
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
    d.text((W / 2, 120), 'NOITES BÍBLICAS', font=CINZEL, fill=(232, 196, 120, 255), anchor='mm')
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
                    '-ss', '600', '-t', str(FIM + 1), '-i', os.path.join(au, 'trilha.wav'), '-i', tmp,
                    '-filter_complex', fil, '-map', '2:v', '-map', '[o]', '-c:v', 'copy', '-c:a', 'aac',
                    '-b:a', '160k', '-movflags', '+faststart', out], check=True)
    os.remove(tmp); print(out)

if __name__ == '__main__':
    main()
