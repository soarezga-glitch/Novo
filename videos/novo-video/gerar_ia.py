"""Gera ilustrações realistas (pintura digital) com um modelo aberto de uso comercial liberado:
Segmind Vega (Apache 2.0) + Segmind VegaRT (LCM, Apache 2.0) — roda no processador, sem serviço pago.
uso: python3 -I gerar_ia.py pasta_saida nome "prompt" [seed] [largura altura passos]
"""
import sys, os, time, torch
from diffusers import StableDiffusionXLPipeline, LCMScheduler

torch.set_num_threads(os.cpu_count())
ESTILO = ', epic biblical digital painting, cinematic light, highly detailed, painterly realism'
NEG = 'text, letters, watermark, signature, logo, blurry, deformed hands, extra fingers, extra limbs, ugly face, cartoon, modern clothes'

_pipe = None


def pipe():
    global _pipe
    if _pipe is None:
        _pipe = StableDiffusionXLPipeline.from_pretrained('segmind/Segmind-Vega', torch_dtype=torch.float32)
        _pipe.load_lora_weights('segmind/Segmind-VegaRT')
        _pipe.fuse_lora()
        _pipe.scheduler = LCMScheduler.from_config(_pipe.scheduler.config)
        _pipe.set_progress_bar_config(disable=True)
    return _pipe


def gerar(saida, prompt, seed=1, w=1024, h=576, passos=6):
    t = time.time()
    img = pipe()(prompt + ESTILO, negative_prompt=NEG, num_inference_steps=passos, guidance_scale=1.5,
                 width=w, height=h, generator=torch.Generator().manual_seed(seed)).images[0]
    img.save(saida, quality=95)
    print(f'ok {os.path.basename(saida)} {time.time() - t:.0f}s', flush=True)


LOTE = [   # (nome, prompt, seed)
    ('porta', 'open wooden door of an ancient stone house at night, bright golden lamplight pouring out of the doorway onto a dusty street, starry night sky, moon, clay jars', 7),
    ('general', 'ancient Israelite general Jephthah walking home on a desert road, bearded man, bronze scale armor over red tunic, cloak, spear, army with banners behind him, dusty hills of Gilead, golden hour', 11),
    ('filha', 'joyful young Israelite woman dancing in a doorway at dusk, playing a tambourine, purple dress with embroidered sash, orange veil, long dark hair, warm lamplight behind her', 5),
    ('joelhos', 'bearded ancient warrior in scale armor kneeling on a dusty street at dusk, tearing his robe, hands on his face in despair, crying, dramatic backlight', 9),
]

if __name__ == '__main__':
    if sys.argv[1] == '--lote':
        for nome, pr, sd in LOTE:
            gerar(os.path.join(sys.argv[2], nome + '.jpg'), pr, sd)
        sys.exit()
    pasta, nome, prompt = sys.argv[1:4]
    seed = int(sys.argv[4]) if len(sys.argv) > 4 else 1
    gerar(os.path.join(pasta, nome + '.jpg'), prompt, seed)
