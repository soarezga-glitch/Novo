"""Treino de personagem realista: RealVisXL V5.0 Lightning (licença OpenRAIL++, uso comercial permitido).
Passos: 1) gera a imagem  2) amplia e refina (hires fix)  3) refaz o rosto de perto e cola de volta.
uso: python3 -I personagem.py --pose retrato|meio|corpo|anda|joelhos [--seed N] [--saida pasta]
"""
import os, sys, time, argparse, torch, numpy as np, cv2
from PIL import Image, ImageFilter
from diffusers import StableDiffusionXLPipeline, StableDiffusionXLImg2ImgPipeline, DPMSolverSDEScheduler

torch.set_num_threads(os.cpu_count())
MODELO = 'SG161222/RealVisXL_V5.0_Lightning'
DT = torch.bfloat16

# ficha fixa do personagem (sempre a mesma descrição = mesmo rosto e roupa)
JEFTE = ('45 year old Israelite warrior, olive skin, dark beard with grey streaks, '
         'red head wrap, dark red tunic, bronze scale vest, brown cloak, leather sandals')
POSES = {
    'retrato': ('close-up portrait, serious expression, {p}', (1344, 768)),
    'meio': ('waist-up shot, right hand on sword hilt at his belt, left arm relaxed, stone village behind, {p}', (1344, 768)),
    'corpo': ('full body, standing on a dusty road, right hand holding a tall spear upright, feet on the ground, desert hills, {p}', (1344, 768)),
    'anda': ('full body, walking toward the camera on a desert road, arms swinging naturally, army far behind, golden hour, {p}', (1344, 768)),
    'joelhos': ('full body, kneeling on both knees in a dusty street, both hands covering his face, weeping, dusk, {p}', (1344, 768)),
}
ESTILO = ', photorealistic film still, correct anatomy, detailed hands'
NEG = ('bad anatomy, extra arms, extra legs, extra fingers, missing fingers, fused fingers, mutated hands, deformed face, '
       'cross-eyed, blurry, cartoon, text, watermark, plate armor, helmet, knight, modern clothes')

_p = {}


def pipes():
    if not _p:
        t2i = StableDiffusionXLPipeline.from_pretrained(MODELO, torch_dtype=DT, variant='fp16')
        t2i.scheduler = DPMSolverSDEScheduler.from_config(t2i.scheduler.config, use_karras_sigmas=True)
        t2i.set_progress_bar_config(disable=True)
        i2i = StableDiffusionXLImg2ImgPipeline(**t2i.components)
        i2i.set_progress_bar_config(disable=True)
        _p['t2i'], _p['i2i'] = t2i, i2i
    return _p['t2i'], _p['i2i']


def rosto(img, prompt, seed):
    """acha o rosto, recorta com margem, refaz em alta resolução e cola de volta com borda suave"""
    g = cv2.cvtColor(np.array(img), cv2.COLOR_RGB2GRAY)
    cas = cv2.CascadeClassifier(cv2.data.haarcascades + 'haarcascade_frontalface_default.xml')
    fs = cas.detectMultiScale(g, 1.1, 5, minSize=(40, 40))
    if len(fs) == 0:
        print('   (rosto não detectado, pulando o refino do rosto)'); return img
    x, y, w, h = max(fs, key=lambda f: f[2] * f[3])
    m = int(max(w, h) * 0.6); x0, y0 = max(0, x - m), max(0, y - m); x1, y1 = min(img.width, x + w + m), min(img.height, y + h + m)
    crop = img.crop((x0, y0, x1, y1)); cw, ch = crop.size
    big = crop.resize((768, int(768 * ch / cw) // 8 * 8), Image.LANCZOS)
    _, i2i = pipes()
    novo = i2i('detailed face of ' + JEFTE + ESTILO, negative_prompt=NEG, image=big, strength=0.38, num_inference_steps=8,
               guidance_scale=1.5, generator=torch.Generator().manual_seed(seed + 7)).images[0].resize((cw, ch), Image.LANCZOS)
    mask = Image.new('L', (cw, ch), 0); mk = Image.new('L', (cw - 2 * m // 2, ch - 2 * m // 2), 255)
    mask.paste(mk, (m // 2, m // 2)); mask = mask.filter(ImageFilter.GaussianBlur(m // 3 + 1))
    out = img.copy(); out.paste(novo, (x0, y0), mask)
    return out


def gerar(pose, seed, pasta):
    t2i, i2i = pipes()
    pr, (w, h) = POSES[pose]
    prompt = pr.format(p=JEFTE) + ESTILO
    t = time.time()
    img = t2i(prompt, negative_prompt=NEG, width=w, height=h, num_inference_steps=6, guidance_scale=1.5,
              generator=torch.Generator().manual_seed(seed)).images[0]
    img.save(os.path.join(pasta, f'{pose}_{seed}_1base.jpg'), quality=92); t1 = time.time() - t
    # hires fix: amplia 1,43x (1920x1098 → corta para 1080) e refina
    grande = img.resize((1920, int(1920 * h / w)), Image.LANCZOS)
    img2 = i2i(prompt, negative_prompt=NEG, image=grande, strength=0.33, num_inference_steps=8, guidance_scale=1.5,
               generator=torch.Generator().manual_seed(seed)).images[0]
    t2 = time.time() - t - t1
    img3 = rosto(img2, prompt, seed)
    img3.save(os.path.join(pasta, f'{pose}_{seed}.jpg'), quality=93)
    print(f'ok {pose} seed {seed}: base {t1:.0f}s, refino {t2:.0f}s, total {time.time() - t:.0f}s', flush=True)


if __name__ == '__main__':
    ap = argparse.ArgumentParser(); ap.add_argument('--pose', nargs='+', default=['retrato'])
    ap.add_argument('--seed', type=int, nargs='+', default=[1]); ap.add_argument('--saida', default='../personagem')
    a = ap.parse_args(); os.makedirs(a.saida, exist_ok=True)
    for po in a.pose:
        for sd in a.seed:
            gerar(po, sd, a.saida)
