"""Vídeo próprio do Facebook (vertical com a imagem horizontal inteira no meio, ~1,5 min): imagens do Jefté, chamada no topo,
pergaminho com frases embaixo, trilha de época.

usage: python3 -I montar.py saida.mp4 [--quadros t1 t2 ...]
"""
import sys, os, subprocess
import cv2, numpy as np
from PIL import Image, ImageDraw, ImageFont
AQUI = os.path.dirname(os.path.abspath(__file__))
os.environ.setdefault('PROJ', os.path.join(AQUI, '..', 'edicao'))
os.environ.setdefault('MAO', os.path.join(AQUI, '..', 'edicao', 'mao_lapis.png'))
sys.path.insert(0, '/home/user/Novo/videos/jefte/edicao')
import render as R

FIM = 92.5
R.FIM = FIM
E2 = [(260, 407), (888, 337), (1316, 279), (719, 707), (1346, 696)]
R.SHOTS = [
    (0, 1, 'cena', 'in'),
    (6.4, 2, 'elem', [(x, y, t) for (x, y), t in zip(E2, [6.6, 8.6, 10.0, 11.0, 12.4])]),
    (15.0, 4, 'cena', 'in'), (23.8, 'j42', 'cena', 'in'),
    (27.2, 8, 'cena', 'in'), (34.0, 9, 'cena', 'in'), (38.8, 10, 'cena', 'in'),
    (44.9, 42, 'elem', [(280, 500, 45.1), (720, 450, 46.4), (1080, 430, 47.4), (1500, 450, 48.2)]),
    (52.6, 18, 'cena', 'in'), (59.9, 20, 'cena', 'in'), (62.7, 21, 'cena', 'in'),
    (67.8, 31, 'cena', 'in'), (72.5, 33, 'cena', 'in'),
    (78.3, 1, 'cena', 'out'), (82.2, 38, 'cena', 'in'), (88.2, 43, 'cena', 'in'),
]

FRASES_TXT = [
    (0.0, 5.9, 'O Talibã começou a apagar o *nome* das mulheres.'),
    (6.6, 10.3, 'No lugar do nome, só uma palavra: "*senhora*".'),
    (12.5, 14.6, 'No papel, ela virou *ninguém*.'),
    (17.4, 23.3, 'A palavra de uma mulher não valia *nada* no tribunal.'),
    (23.9, 26.9, 'Deus faz exatamente o *contrário*.'),
    (27.4, 31.6, 'Agar: escrava, grávida, sozinha no *deserto*.'),
    (34.2, 38.6, 'O anjo a chamou pelo *nome*.'),
    (43.2, 44.6, 'Tu és o Deus que me *vê*.'),
    (48.2, 49.4, '*Curta* este vídeo agora.'),
    (54.1, 59.6, '12 anos chamada de *impura*.'),
    (62.8, 67.6, 'Jesus parou a multidão e disse: *Filha*.'),
    (72.6, 77.8, 'Ela o reconheceu quando ele disse o seu nome: *Maria*.'),
    (78.4, 80.4, 'Os homens apagam *nomes*.'),
    (82.3, 84.9, 'Chamei-te pelo teu nome. Tu és *meu*.'),
    (85.4, 87.9, 'Nas palmas das minhas mãos eu te *gravei*.'),
    (88.4, 91.9, 'Siga a página *Noites Bíblicas*.'),
]
R.MAXW = 880
FRASES = [R.Frase(s, e, t, FRASES_TXT[j + 1][0] - 0.7 if j + 1 < len(FRASES_TXT) else None)
          for j, (s, e, t) in enumerate(FRASES_TXT)]

# chamada no topo: (início, parte branca, parte amarela)
TOPO = [
    (0.0, 'O TALIBÃ APAGOU', 'O NOME DELAS'),
    (23.8, 'DEUS FEZ', 'O CONTRÁRIO'),
    (44.9, 'CURTA SE VOCÊ', 'CRÊ NISSO'),
    (52.6, 'JESUS A CHAMOU', 'DE FILHA'),
    (67.8, 'ELE DISSE', 'O NOME DELA'),
    (78.3, 'DEUS SABE', 'O SEU NOME'),
    (88.2, 'SIGA A PÁGINA', 'NOITES BÍBLICAS'),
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
                    '-ss', '300', '-t', str(FIM + 1), '-i', os.path.join(AQUI, '..', 'audio', 'trilha.wav'), '-i', tmp,
                    '-filter_complex', fil, '-map', '2:v', '-map', '[o]', '-c:v', 'copy', '-c:a', 'aac',
                    '-b:a', '160k', '-movflags', '+faststart', out], check=True)
    os.remove(tmp); print(out)

if __name__ == '__main__':
    main()
