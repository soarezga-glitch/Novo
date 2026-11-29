"""Thumbnails 1280x720 do vídeo do dízimo (foto do Pixabay + texto Anton).

uso: python3 -I thumbnail.py   -> thumb-A-*.jpg e thumb-B-*.jpg
A foto de fundo é uma chave de midia/ (foto .jpg ou um quadro de um clipe .mp4).
"""
import os, subprocess
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageEnhance

AQUI = os.path.dirname(os.path.abspath(__file__))
MID = os.path.join(AQUI, 'midia')
W, H = 1280, 720
OURO, BRANCO, PRETO = (255, 196, 40), (255, 255, 255), (10, 6, 2)


def fonte(n, t):
    return ImageFont.truetype(os.path.join(AQUI, 'fontes', n), t)


def fundo(chave, momento=None):
    jpg = os.path.join(MID, chave + '.jpg')
    if not os.path.exists(jpg):
        mp4 = os.path.join(MID, chave + '.mp4')
        jpg = os.path.join(MID, f'_thumb_{chave}.jpg')
        subprocess.run(['ffmpeg', '-y', '-v', 'error', '-ss', str(momento or 2), '-i', mp4, '-frames:v', '1', '-q:v', '2', jpg],
                       check=True)
    img = Image.open(jpg).convert('RGB')
    s = max(W / img.width, H / img.height)
    img = img.resize((round(img.width * s), round(img.height * s)), Image.LANCZOS)
    x0, y0 = (img.width - W) // 2, (img.height - H) // 2
    return img.crop((x0, y0, x0 + W, y0 + H))


def gerar(saida, chave, linhas, lado='esq', momento=None):
    """linhas: (texto, tamanho, cor). O texto fica do lado `lado`; o outro lado mostra a foto."""
    img = ImageEnhance.Contrast(ImageEnhance.Color(fundo(chave, momento)).enhance(1.1)).enhance(1.12)
    a = np.asarray(img).astype(np.float32)
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    u = xx if lado == 'esq' else W - xx
    escurece = np.clip((u - 240) / 560, 0, 1) ** 1.3          # escuro onde vai o texto
    vin = 1 - 0.45 * np.clip(np.hypot((xx - W / 2) / W, (yy - H / 2) / H) - 0.25, 0, 1)
    a *= (0.16 + 0.84 * escurece)[..., None] * vin[..., None]
    a *= np.array([1.04, 0.98, 0.9], np.float32)               # quente, como o vídeo
    img = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))
    d = ImageDraw.Draw(img)
    y = 70
    for txt, tam, cor in linhas:
        f = fonte('anton.ttf', tam)
        while d.textlength(txt, font=f) > W * 0.6:
            f = fonte('anton.ttf', f.size - 4)
        x = 50 if lado == 'esq' else W - 50 - d.textlength(txt, font=f)
        d.text((x, y), txt, font=f, fill=cor, stroke_width=max(6, f.size // 12), stroke_fill=PRETO)
        y += f.size * 1.12
    img.save(os.path.join(AQUI, saida), quality=95)
    print('ok', saida)


if __name__ == '__main__':
    gerar('thumb-A-jesus-nunca-cobrou.jpg', 'thumb_oferta',
          [('JESUS NUNCA', 96, BRANCO), ('COBROU', 150, OURO), ('O DÍZIMO', 150, OURO), ('POR QUÊ?', 74, BRANCO)])
    gerar('thumb-B-dizimo-nao-era-dinheiro.jpg', 'thumb_moedas',
          [('O DÍZIMO', 120, BRANCO), ('NÃO ERA', 120, BRANCO), ('DINHEIRO', 150, OURO)])
