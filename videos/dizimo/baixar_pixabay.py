"""Busca e baixa do Pixabay um vídeo (ou foto) para cada chave de MIDIA (em cenas.py).

uso:
  python3 -I baixar_pixabay.py            -> baixa o que falta em midia/, grava midia/indice.json (créditos)
  python3 -I baixar_pixabay.py normalizar -> midia/norm/ (1920x1080) e midia/norm_v/ (1080x1920), 30 fps, sem áudio
  python3 -I baixar_pixabay.py folha      -> midia/folha.jpg: um quadro de cada clipe, para revisar as escolhas

A chave da API vem da variável de ambiente PIXABAY_API_KEY.
Escolha: o resultado nº N (cenas.MIDIA) entre os que são horizontais, longos o bastante para a cena
e ainda não usados por outra chave. Para trocar um clipe, fixe o id em cenas.ESCOLHA ou apague a linha
dele em midia/indice.json e rode de novo.
"""
import os, sys, json, time, subprocess, urllib.request, urllib.parse
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import cenas

AQUI = os.path.dirname(os.path.abspath(__file__))
MID = os.path.join(AQUI, 'midia')
INDICE = os.path.join(MID, 'indice.json')
CHAVE = os.environ.get('PIXABAY_API_KEY', '').strip()


def api(caminho, **q):
    q.update(key=CHAVE, safesearch='true', per_page=50)
    url = f'https://pixabay.com/api/{caminho}?' + urllib.parse.urlencode(q)
    for tent in range(4):
        try:
            with urllib.request.urlopen(url, timeout=40) as r:
                return json.load(r)
        except urllib.error.HTTPError as e:
            corpo = e.read().decode('utf-8', 'replace')[:200]
            if e.code == 429:
                time.sleep(30); continue
            raise SystemExit(f'Pixabay respondeu {e.code}: {corpo}')
        except Exception:
            time.sleep(3 * (tent + 1))
    raise SystemExit('Pixabay não respondeu')


def baixar(url, destino):
    tmp = destino + '.part'
    req = urllib.request.Request(url, headers={'User-Agent': 'Mozilla/5.0'})
    with urllib.request.urlopen(req, timeout=120) as r, open(tmp, 'wb') as f:
        while True:
            b = r.read(1 << 20)
            if not b:
                break
            f.write(b)
    os.replace(tmp, destino)


def precisa():
    """quantos segundos cada chave precisa (a tomada mais longa dela)"""
    out = {}
    for i, (ini, chave, _c, _m) in enumerate(cenas.CENAS):
        fim = cenas.CENAS[i + 1][0] if i + 1 < len(cenas.CENAS) else cenas.FIM
        out[chave] = out.get(chave, 0) + (fim - ini)
    for k in getattr(cenas, 'EXTRAS', []):
        out.setdefault(k, 0)
    return out


def escolher_video(chave, busca, n, minimo, usados):
    hits = api('videos/', q=busca, video_type='film')['hits']
    if chave in cenas.ESCOLHA:
        hits = [h for h in hits if h['id'] == cenas.ESCOLHA[chave]] or \
            api('videos/', id=cenas.ESCOLHA[chave])['hits']
    bons = []
    for h in hits:
        v = h['videos']
        arq = next((v[k] for k in ('medium', 'large') if v.get(k, {}).get('width', 0) >= 1920), None)
        if not arq or arq['width'] / max(arq['height'], 1) < 1.6 or h['id'] in usados:
            continue
        bons.append((h, arq))
    longos = [b for b in bons if b[0]['duration'] >= min(minimo + 1, 20)]
    lista = longos or bons
    if not lista:
        return None
    h, arq = lista[min(n, len(lista) - 1)]
    return {'id': h['id'], 'tipo': 'video', 'busca': busca, 'url': arq['url'], 'largura': arq['width'],
            'duracao': h['duration'], 'autor': h['user'], 'pagina': h['pageURL'], 'tags': h['tags']}


def escolher_foto(chave, busca, n, usados):
    q = {'id': cenas.ESCOLHA[chave]} if chave in cenas.ESCOLHA else {'q': busca, 'image_type': 'photo',
                                                                      'orientation': 'horizontal'}
    hits = [h for h in api('', **q)['hits'] if h['id'] not in usados and h['imageWidth'] >= 1920]
    if not hits:
        return None
    h = hits[min(n, len(hits) - 1)]
    return {'id': h['id'], 'tipo': 'foto', 'busca': busca, 'url': h['largeImageURL'], 'largura': h['imageWidth'],
            'autor': h['user'], 'pagina': h['pageURL'], 'tags': h['tags']}


def principal():
    if not CHAVE:
        raise SystemExit('defina PIXABAY_API_KEY')
    os.makedirs(MID, exist_ok=True)
    ind = json.load(open(INDICE)) if os.path.exists(INDICE) else {}
    usados = {v['id'] for v in ind.values()}
    need = precisa()
    for chave, (tipo, busca, n) in cenas.MIDIA.items():
        if chave not in need:
            continue
        ext = '.mp4' if tipo == 'video' else '.jpg'
        destino = os.path.join(MID, chave + ext)
        if chave in ind and os.path.exists(destino):
            continue
        if chave not in ind:
            e = escolher_video(chave, busca, n, need[chave], usados) if tipo == 'video' else \
                escolher_foto(chave, busca, n, usados)
            if not e:
                print(f'!! nada serve para {chave} ({busca})'); continue
            ind[chave] = e; usados.add(e['id'])
        print(f"{chave:20s} {ind[chave]['id']:>9}  {ind[chave].get('duracao', '-'):>3}s  {ind[chave]['tags']}", flush=True)
        baixar(ind[chave]['url'], destino)
        json.dump(ind, open(INDICE, 'w'), ensure_ascii=False, indent=1)
    faltam = [k for k in need if k not in ind]
    print('ok' if not faltam else f'faltam: {faltam}')


def normalizar():
    """deixa cada clipe pronto para o render: tamanho exato, 30 fps, quadro-chave a cada 1 s"""
    for pasta, (w, h) in (('norm', (1920, 1080)), ('norm_v', (1080, 1920))):
        if pasta == 'norm_v' and 'v' not in sys.argv[2:]:
            continue
        os.makedirs(os.path.join(MID, pasta), exist_ok=True)
        for arq in sorted(os.listdir(MID)):
            if not arq.endswith('.mp4'):
                continue
            dst = os.path.join(MID, pasta, arq)
            if os.path.exists(dst):
                continue
            vf = f'scale={w}:{h}:force_original_aspect_ratio=increase:flags=lanczos,crop={w}:{h},fps=30,format=yuv420p'
            subprocess.run(['ffmpeg', '-y', '-v', 'error', '-i', os.path.join(MID, arq), '-vf', vf, '-an',
                            '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '17', '-g', '30', dst], check=True)
            print(pasta, arq, flush=True)


def folha():
    from PIL import Image, ImageDraw, ImageFont
    ind = json.load(open(INDICE))
    chaves = [k for k in cenas.MIDIA if k in ind]
    cw, ch, cols = 384, 216, 6
    linhas = (len(chaves) + cols - 1) // cols
    img = Image.new('RGB', (cw * cols, (ch + 30) * linhas), (20, 20, 20))
    d = ImageDraw.Draw(img); f = ImageFont.truetype(os.path.join(AQUI, 'fontes', 'anton.ttf'), 20)
    for i, k in enumerate(chaves):
        src = os.path.join(MID, k + ('.mp4' if ind[k]['tipo'] == 'video' else '.jpg'))
        tmp = os.path.join(MID, '_q.jpg')
        if ind[k]['tipo'] == 'video':
            meio = ind[k].get('duracao', 4) / 2
            subprocess.run(['ffmpeg', '-y', '-v', 'error', '-ss', str(meio), '-i', src, '-frames:v', '1', tmp], check=True)
        else:
            tmp = src
        q = Image.open(tmp).convert('RGB').resize((cw, ch))
        x, y = (i % cols) * cw, (i // cols) * (ch + 30)
        img.paste(q, (x, y)); d.text((x + 6, y + ch + 2), f"{k}  #{ind[k]['id']}", font=f, fill=(255, 200, 60))
    img.save(os.path.join(MID, 'folha.jpg'), quality=85)
    print('ok midia/folha.jpg')


if __name__ == '__main__':
    modo = sys.argv[1] if len(sys.argv) > 1 else 'baixar'
    {'baixar': principal, 'normalizar': normalizar, 'folha': folha}[modo]()
