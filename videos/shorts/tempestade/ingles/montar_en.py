# Tempestade (Marcos 4) em inglês: narração em inglês (pausas encurtadas) + piano calmo, cada cena na sua frase,
# sem nenhum texto na tela. Cena 4 só com a tempestade (esticada); na cena 5 o mar acalma em "the wind stopped".
import subprocess, glob, re, numpy as np, wave
U = "/root/.claude/uploads/94a4c3e8-2639-5ba7-8b26-7b1b2821f111"
NARR = glob.glob(f"{U}/b7ac565f-*.mp3")[0]
# clipe de cada cena e onde a fala começava nele
CENAS = [("7b76ce06", 1.00), ("30b507da", 0.10), ("b6681310", 1.30), ("8e32aa50", None),
         ("93120a34", None), ("9b28ac66", 3.00), ("cd45409b", 1.60), ("bdc1c1aa", 1.30)]
TEMPESTADE = (0.2, 4.4)   # cena 4: só a parte com o mar bravo
CALMA = 4.45              # cena 5: momento em que o mar acalma no clipe
SR, X, HOLD, LEAD, GAP = 44100, 0.35, 1.0, 0.20, 0.36
# 1) narração: pausas > 0,45 s viram ~0,36 s
raw = subprocess.run(["ffmpeg", "-v", "quiet", "-i", NARR, "-f", "s16le", "-ac", "1", "-ar", str(SR), "-"], capture_output=True).stdout
x = np.frombuffer(raw, np.int16).astype(np.float32) / 32768
log = subprocess.run(["ffmpeg", "-i", NARR, "-af", "silencedetect=n=-40dB:d=0.25", "-f", "null", "-"], capture_output=True, text=True).stderr
ss = [float(v) for v in re.findall(r"silence_start: ([0-9.]+)", log)]
se = [float(v) for v in re.findall(r"silence_end: ([0-9.]+)", log)]
sil = [(a, b) for a, b in zip(ss, se) if b - a > 0.45 and b < len(x) / SR - 0.05]
cortes = [(a + GAP / 2, b - GAP / 2) for a, b in sil]
partes, last = [], 0.0
for a, b in cortes: partes.append((last, a)); last = b
partes.append((last, len(x) / SR))
fx = int(0.012 * SR); y = np.zeros(0, np.float32)
for a, b in partes:
    seg = x[int(a * SR):int(b * SR)].copy()
    seg[:fx] *= np.linspace(0, 1, fx); seg[-fx:] *= np.linspace(1, 0, fx)
    y = np.concatenate([y, seg])
def novo(t):  # tempo antigo -> novo
    r = t
    for a, b in cortes:
        if t >= b: r -= (b - a)
        elif t > a: r -= (t - a)
    return r + LEAD
with wave.open("narr_en.wav", "wb") as w:
    w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((y * 32767).astype(np.int16).tobytes())
# 2) fronteiras das cenas = meio das pausas entre as frases de cada cena
FRONT = [(2.62, 3.30), (7.20, 7.85), (12.274, 12.538), (17.269, 17.884), (24.668, 25.259), (28.381, 29.104), (33.608, 34.391)]
VENTO = 20.50   # "And the wind stopped"
B = [0.0] + [novo((a + b) / 2) for a, b in FRONT]
fim_voz = LEAD + len(y) / SR
T = fim_voz + 0.3 + HOLD
# 3) vídeo
inp, fc = [], []
n = len(CENAS)
for i, (k, a) in enumerate(CENAS):
    inp += ["-i", glob.glob(f"{U}/{k}-*.mp4")[0]]
    if i == 0: L = B[1] + X / 2
    elif i < n - 1: L = B[i + 1] - B[i] + X
    else: L = T - (B[i] - X / 2)
    if i == 3:
        va, vb = TEMPESTADE
        v = f"[{i}:v]trim={va}:{vb},setpts=(PTS-STARTPTS)*{L / (vb - va):.4f},scale=1080:1920:flags=lanczos,fps=30,setsar=1"
        print("cena 4: tempestade esticada %.2fx" % (L / (vb - va)))
        fc.append(v + f"[v{i}]"); continue
    if i == 4:
        a = CALMA - (novo(VENTO) - (B[4] - X / 2))
        print("cena 5 começa no clipe em %.2f s (calmaria em 'wind stopped')" % a)
    usa = min(L, 10.0 - 0.05)
    a = max(0.0, min(a, 10.0 - 0.05 - usa))
    v = f"[{i}:v]trim={a:.3f}:{a + usa:.3f},setpts=PTS-STARTPTS,scale=1080:1920:flags=lanczos,fps=30,setsar=1"
    if L > usa: v += f",tpad=stop_mode=clone:stop_duration={L - usa + 0.05:.3f}"
    if i == n - 1: v += f",fade=t=out:st={L - 0.6:.3f}:d=0.6"
    fc.append(v + f"[v{i}]")
pv = "v0"
for i in range(1, n):
    fc.append(f"[{pv}][v{i}]xfade=transition=fade:duration={X}:offset={B[i] - X / 2:.3f}[xv{i}]"); pv = f"xv{i}"
fc.append(f"[{pv}]null[vo]")
# 4) áudio: voz + piano (com ducking leve)
subprocess.run(["python3", "-I", "piano.py", "piano.wav", f"{T:.2f}"], check=True)
fc.append(f"[{n}:a]adelay={int(LEAD * 1000)},apad=whole_dur={T:.3f},aresample=48000,highpass=f=70,acompressor=threshold=-20dB:ratio=2.5:attack=8:release=150,loudnorm=I=-15:TP=-2,aformat=channel_layouts=stereo,asplit[va][vs]")
fc.append(f"[{n + 1}:a]aresample=48000,apad=whole_dur={T:.3f},loudnorm=I=-28:TP=-8[m]")
fc.append("[m][vs]sidechaincompress=threshold=0.03:ratio=3:attack=40:release=600[md]")
fc.append(f"[va][md]amix=inputs=2:duration=longest:normalize=0,atrim=0:{T:.3f},afade=t=out:st={T - 2.2:.3f}:d=2.2,loudnorm=I=-14:TP=-1.5:LRA=11[ao]")
inp += ["-i", "narr_en.wav", "-i", "piano.wav"]
subprocess.run(["ffmpeg", "-y", "-v", "error", *inp, "-filter_complex", ";".join(fc), "-map", "[vo]", "-map", "[ao]",
                "-c:v", "libx264", "-preset", "medium", "-crf", "20", "-pix_fmt", "yuv420p", "-r", "30",
                "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-movflags", "+faststart", "storm-en-short.mp4"], check=True)
print("cenas começam em:", " ".join(f"{b:.2f}" for b in B), "| duração %.1f s" % T)
