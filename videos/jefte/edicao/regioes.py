"""Detecta as regiões desenháveis (vinhetas ou elementos) de uma imagem sobre papel."""
import cv2, numpy as np
W, H = 1920, 1080

def carregar(p):
    return cv2.resize(cv2.imread(p), (W, H), interpolation=cv2.INTER_CUBIC)

def cor_papel(img):
    lab = cv2.cvtColor(img, cv2.COLOR_BGR2LAB).reshape(-1, 3)
    L = lab[:, 0]
    sel = lab[L > np.percentile(L, 60)]
    return np.median(sel, axis=0)

def regioes(img, tipo, margem=45):
    lab = cv2.cvtColor(img, cv2.COLOR_BGR2LAB).astype(np.float32)
    pap = cor_papel(img)
    d = np.sqrt(((lab - pap) ** 2 * [1.0, 2.0, 2.0]).sum(-1))
    d = cv2.GaussianBlur(d, (0, 0), 3)
    m = (d > 28).astype(np.uint8)
    m[:margem] = 0; m[-margem:] = 0; m[:, :margem] = 0; m[:, -margem:] = 0
    k = 7 if tipo == 'dividida' else 31
    m = cv2.morphologyEx(m, cv2.MORPH_CLOSE, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (k, k)))
    m = cv2.morphologyEx(m, cv2.MORPH_OPEN, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (9, 9)))
    n, lab_, st, cen = cv2.connectedComponentsWithStats(m)
    out = []
    for i in range(1, n):
        x, y, w, h, a = st[i]
        if a < (20000 if tipo == 'dividida' else 2500): continue
        mm = (lab_ == i).astype(np.uint8)
        # preenche buracos
        cs, _ = cv2.findContours(mm, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
        mm = np.zeros_like(mm); cv2.drawContours(mm, cs, -1, 1, -1)
        out.append({'mask': mm, 'bbox': (x, y, w, h), 'c': (cen[i][0], cen[i][1]), 'area': a})
    if tipo == 'dividida':
        # vinhetas: retângulo do bbox (as bordas irregulares ficam dentro)
        out.sort(key=lambda r: -r['area']); out = out[:3]
        for r in out:
            x, y, w, h = r['bbox']; mm = np.zeros((H, W), np.uint8); mm[y:y+h, x:x+w] = 1; r['mask'] = mm
        out.sort(key=lambda r: r['c'][0])
    return out, pap

if __name__ == '__main__':
    import sys
    for p in sys.argv[1:]:
        tipo = 'dividida' if 'D' in p.split('/')[-1] else 'elem'
        path, tipo = p.split(':')
        img = carregar(path); rs, pap = regioes(img, tipo)
        vis = img.copy()
        for i, r in enumerate(rs):
            x, y, w, h = r['bbox']; cv2.rectangle(vis, (x, y), (x+w, y+h), (0, 0, 255), 4)
            cv2.putText(vis, str(i), (int(r['c'][0]), int(r['c'][1])), 0, 3, (255, 0, 0), 6)
        print(path, len(rs), [r['bbox'] for r in rs])
        cv2.imwrite('/tmp/claude-0/-home-user-Novo/94a4c3e8-2639-5ba7-8b26-7b1b2821f111/scratchpad/reg_' + path.split('/')[-1], cv2.resize(vis, (960, 540)))
