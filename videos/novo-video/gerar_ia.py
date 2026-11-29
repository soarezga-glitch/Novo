"""Gera ilustrações realistas (pintura digital) com um modelo aberto de uso comercial liberado:
Segmind Vega (Apache 2.0) + Segmind VegaRT (LCM, Apache 2.0) — roda no processador, sem serviço pago.
uso: python3 -I gerar_ia.py pasta_saida nome "prompt" [seed] [largura altura passos]
"""
import sys, os, time, torch
from diffusers import StableDiffusionXLPipeline, LCMScheduler

torch.set_num_threads(os.cpu_count())
ESTILO = ', epic biblical digital painting, cinematic light, highly detailed, painterly realism'
NEG = ('text, letters, watermark, signature, logo, blurry, deformed hands, extra fingers, extra limbs, ugly face, cartoon, modern clothes, '
       'cleavage, low neckline, revealing clothes, medieval, plate armor, knight, gothic, castle, cathedral, roman legionary helmet')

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


def gerar(saida, prompt, seed=1, w=1152, h=640, passos=6):
    t = time.time()
    img = pipe()(prompt + ESTILO, negative_prompt=NEG, num_inference_steps=passos, guidance_scale=1.5,
                 width=w, height=h, generator=torch.Generator().manual_seed(seed)).images[0]
    img.save(saida, quality=95)
    print(f'ok {os.path.basename(saida)} {time.time() - t:.0f}s', flush=True)


LOTE = [   # (nome, prompt, seed) — abertura de Jefté
    ('porta_a', 'ancient stone house at night, its wooden door wide open, bright warm golden lamplight streaming out of the doorway and spilling onto the dusty street, starry sky, olive tree', 21),
    ('porta_b', 'night, open doorway of a humble ancient Israelite stone house glowing with warm orange light from oil lamps inside, light rays on the ground, stars, quiet village', 33),
    ('porta_c', 'close view of an open wooden door in an ancient stone wall at night, golden light pouring out, long light rays on stone steps, clay jars beside the door', 44),
    ('exercito', 'ancient Israelite army marching home along a dusty desert road at golden hour, spears and banners, leather and bronze armor, dust clouds, rocky hills of Gilead', 12),
    ('general', 'bearded ancient Israelite general walking on a desert road, simple bronze scale armor over red tunic, brown cloak, spear, army behind him, hills of Gilead, golden hour', 11),
    ('filha_a', 'young Israelite woman dancing joyfully in the doorway of a stone house at dusk, playing a tambourine, modest long dress with high neckline and long sleeves, head covered with orange veil, warm lamplight behind her', 5),
    ('filha_b', 'happy young Hebrew girl in modest long purple robe and head scarf, shaking a tambourine above her head and dancing in a village street at dusk, other women behind her, warm light', 8),
    ('joelhos_a', 'bearded ancient Israelite warrior in simple leather and bronze armor kneeling in the dust of a village street at dusk, tearing his tunic, hands on his face, grief, mud brick houses behind', 9),
    ('joelhos_b', 'ancient Middle Eastern warrior fallen to his knees in a dusty road, head in his hands, crying in despair, torn red tunic, bronze scale armor, dramatic sunset backlight, stone houses', 19),
    ('voto', 'ancient bearded Israelite commander standing on a hill before battle, raising his hands to the sky in a solemn vow, army camp with tents below, dramatic clouds, evening light', 14),
    ('retrato', 'close-up portrait of a stern bearded ancient Israelite warrior, weathered face, deep sorrowful eyes, head cloth, bronze scale armor, dark background, rim light', 23),
    ('altar', 'ancient stone altar on a hill at night with a large fire burning on top, smoke rising to the stars, flickering orange light on the stones', 31),
    ('moria', 'Mount Moriah at dawn, old man Abraham and his young son Isaac walking up a rocky mountain path, the boy carrying firewood, first sunlight', 27),
    ('biblia', 'ancient open scroll and old bible on a wooden table lit by a small clay oil lamp at night, warm light, dust in the air, cozy and solemn', 41),
    ('cruz', 'a wooden cross on a hill at sunset, dramatic golden sky with clouds and light rays, Jerusalem far away', 52),
    ('lamparina', 'small clay oil lamp burning on a stone window sill at night, ancient village and starry sky outside, peaceful', 61),
]

if __name__ == '__main__':
    if sys.argv[1] == '--lote':
        for nome, pr, sd in LOTE:
            if not os.path.exists(os.path.join(sys.argv[2], nome + '.jpg')):
                gerar(os.path.join(sys.argv[2], nome + '.jpg'), pr, sd)
        sys.exit()
    pasta, nome, prompt = sys.argv[1:4]
    seed = int(sys.argv[4]) if len(sys.argv) > 4 else 1
    gerar(os.path.join(pasta, nome + '.jpg'), prompt, seed)
