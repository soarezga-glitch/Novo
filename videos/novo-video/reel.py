"""Reel vertical (1080x1920) do vídeo do dízimo: 3 trechos do vídeo final + título em cima + chamada embaixo.
uso: python3 -I reel.py
"""
import os, subprocess
from PIL import Image, ImageDraw, ImageFont
AQUI = os.path.dirname(os.path.abspath(__file__))
R = lambda n: os.path.join(AQUI, 'render', n)
TRECHOS = [(0.0, 15.7), (208.4, 232.0), (450.6, 466.2)]
W, H = 1080, 1920
anton = lambda t: ImageFont.truetype(os.path.join(AQUI, 'teste', 'fontes', 'anton.ttf'), t)
TINTA, VERM, CREME = (18, 10, 3), (179, 38, 30), (255, 244, 224)

# fundo de papel vertical + textos
fundo = Image.open(os.path.join(AQUI, 'teste', 'fundo.jpg')).convert('RGB')
fundo = fundo.resize((int(fundo.width * H / fundo.height), H)).crop(((int(fundo.width * H / fundo.height) - W) // 2, 0, (int(fundo.width * H / fundo.height) - W) // 2 + W, H))
d = ImageDraw.Draw(fundo)
def centro(y, txt, f, cor):
    d.text(((W - d.textlength(txt, font=f)) / 2, y), txt, font=f, fill=cor)
centro(170, 'POR QUE JESUS', anton(128), TINTA)
centro(320, 'NUNCA COBROU', anton(128), TINTA)
f = anton(128); txt = 'O DÍZIMO?'; w = d.textlength(txt, font=f)
d.rounded_rectangle(((W - w) / 2 - 28, 478, (W + w) / 2 + 28, 640), 22, fill=VERM)
centro(482, txt, f, CREME)
centro(1420, 'A RESPOSTA ESTÁ NA BÍBLIA', anton(64), TINTA)
f = anton(70); txt = 'VÍDEO COMPLETO NO YOUTUBE'; w = d.textlength(txt, font=f)
d.rounded_rectangle(((W - w) / 2 - 26, 1530, (W + w) / 2 + 26, 1650), 20, fill=(31, 78, 140))
centro(1534, txt, f, CREME)
centro(1680, 'Noites Bíblicas', anton(54), TINTA)
fundo.save(R('reel_fundo.png'))

# corta os trechos (cada um aberto separado, para não estourar a memória) e junta
entradas, partes = [], []
for i, (a, b) in enumerate(TRECHOS):
    entradas += ['-ss', str(a), '-t', str(b - a), '-i', R('dizimo-final.mp4')]
    partes.append(f'[{i}:v]setpts=PTS-STARTPTS,fade=t=in:st=0:d=0.25,fade=t=out:st={b - a - 0.25:.2f}:d=0.25[v{i}];'
                  f'[{i}:a]asetpts=PTS-STARTPTS,afade=t=in:d=0.1,afade=t=out:st={b - a - 0.25:.2f}:d=0.25[a{i}]')
n = len(TRECHOS)
filtro = ';'.join(partes) + ';' + ''.join(f'[v{i}][a{i}]' for i in range(n)) + \
    f'concat=n={n}:v=1:a=1[cv][ca];[cv]scale={W}:-2[esc];[{n}:v][esc]overlay=0:720:shortest=1[saida]'
subprocess.run(['ffmpeg', '-y', '-v', 'error'] + entradas + ['-loop', '1', '-framerate', '30', '-i', R('reel_fundo.png'),
                '-filter_complex', filtro, '-map', '[saida]', '-map', '[ca]', '-c:v', 'libx264', '-preset', 'medium',
                '-crf', '20', '-pix_fmt', 'yuv420p', '-r', '30', '-c:a', 'aac', '-b:a', '160k', '-movflags', '+faststart',
                R('reel-dizimo-facebook.mp4')], check=True)
print('ok', R('reel-dizimo-facebook.mp4'))
