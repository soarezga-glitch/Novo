"""Gera o fundo de papel amassado cor de areia (1920x1080). uso: python3 -I fundo.py"""
import numpy as np, cv2
W, H = 1920, 1080
rng = np.random.default_rng(7)
def ruido(escala, oit=5):
    acc = np.zeros((H, W), np.float32); amp = 1.0; tot = 0
    for o in range(oit):
        s = max(2, int(escala / 2 ** o))
        n = rng.normal(0, 1, (H // s + 2, W // s + 2)).astype(np.float32)
        acc += cv2.resize(n, (W, H), interpolation=cv2.INTER_CUBIC) * amp
        tot += amp; amp *= 0.55
    return acc / tot
# relevo do amassado: facetas (Voronoi) com inclinações diferentes + vincos finos
pts = rng.uniform(0, 1, (90, 2)) * [W, H]
pequeno = (W // 4, H // 4)
yy4, xx4 = np.mgrid[0:pequeno[1], 0:pequeno[0]].astype(np.float32) * 4
d = np.stack([np.hypot(xx4 - x, yy4 - y) for x, y in pts], -1)
idx = d.argmin(-1)
inc = rng.normal(0, 1, (len(pts), 2)).astype(np.float32)
fx = cv2.resize(inc[idx, 0], (W, H), interpolation=cv2.INTER_NEAREST)
fy = cv2.resize(inc[idx, 1], (W, H), interpolation=cv2.INTER_NEAREST)
faceta = cv2.GaussianBlur(fx * -0.6 + fy * -0.4, (0, 0), 6)
vinco = 1.0 - np.abs(ruido(420, 3))
vinco = cv2.GaussianBlur(vinco, (0, 0), 1.2)
gx = cv2.Sobel(vinco, cv2.CV_32F, 1, 0, ksize=3); gy = cv2.Sobel(vinco, cv2.CV_32F, 0, 1, ksize=3)
luz = np.clip(1 + faceta * 0.045 + (gx * -0.9 + gy * -0.6) * 0.9, 0.86, 1.1)
fibra = 1 + ruido(6, 2) * 0.03 + ruido(40, 3) * 0.022
yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
r = np.hypot((xx - W * 0.5) / (W * 0.6), (yy - H * 0.45) / (H * 0.62))
vin = 1 - 0.38 * np.clip(r - 0.35, 0, 1) ** 1.5
areia = np.array([150, 197, 228], np.float32)  # BGR de um bege areia (#E4C596)
img = areia * (luz * fibra * vin)[..., None]
# manchas leves de envelhecimento
mancha = np.clip(ruido(180, 3) * 1.6 - 0.6, 0, 1)[..., None]
img = img * (1 - 0.06 * mancha) + np.array([70, 110, 150], np.float32) * 0.10 * mancha
cv2.imwrite('fundo.jpg', np.clip(img, 0, 255).astype(np.uint8), [cv2.IMWRITE_JPEG_QUALITY, 95])
print('ok')
