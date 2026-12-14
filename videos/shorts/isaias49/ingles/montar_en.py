# Isaías 49 em inglês: troca a voz pela narração em inglês (pausas encurtadas), piano calmo de fundo,
# cada cena sincronizada com a sua frase, gatilho em inglês nos 3 primeiros segundos e "ISAIAH 49" no final.
import subprocess, glob, re, numpy as np, wave
U = "/root/.claude/uploads/94a4c3e8-2639-5ba7-8b26-7b1b2821f111"
NARR = glob.glob(f"{U}/2c8c159a-*.mp3")[0]
# clipe de cada cena e onde a fala começava nele
CENAS = [("f575c878", 2.15), ("7c873955", 1.60), ("63627221", 1.80), ("3d0894c9", 2.75),
         ("5ca856a5", 2.75), ("a778233f", 1.75), ("cdf1515e", 2.23), ("8a33b02f", 0.05)]
SR, X, HOLD, LEAD, GAP = 44100, 0.35, 2.5, 0.20, 0.36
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
FRONT = [(2.956, 3.607), (9.308, 9.959), (12.742, 13.446), (15.756, 16.432), (19.487, 20.504), (24.584, 24.858), (28.552, 29.202)]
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
    usa = min(L, 10.0 - 0.05)
    a = max(0.0, min(a, 10.0 - 0.05 - usa))
    v = f"[{i}:v]trim={a:.3f}:{a + usa:.3f},setpts=PTS-STARTPTS,scale=1080:1920:flags=lanczos,fps=30,setsar=1"
    if L > usa: v += f",tpad=stop_mode=clone:stop_duration={L - usa + 0.05:.3f}"
    if i == n - 1: v += f",fade=t=out:st={L - 0.6:.3f}:d=0.6"
    fc.append(v + f"[v{i}]")
pv = "v0"
for i in range(1, n):
    fc.append(f"[{pv}][v{i}]xfade=transition=fade:duration={X}:offset={B[i] - X / 2:.3f}[xv{i}]"); pv = f"xv{i}"
def ts(t): return f"0:{int(t // 60):02d}:{t % 60:05.2f}"
ass = f"""[Script Info]
ScriptType: v4.00+
PlayResX: 1080
PlayResY: 1920

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Tit,Inter ExtraBold,88,&H00FFFFFF,&H00FFFFFF,&H00000000,&H90000000,1,0,0,0,100,100,1,0,1,7,4,8,50,50,1070,1
Style: Fim,Inter ExtraBold,110,&H00FFFFFF,&H00FFFFFF,&H00000000,&H90000000,1,0,0,0,100,100,1,0,1,7,4,8,50,50,270,1
Style: Fim2,Inter ExtraBold,64,&H00FFFFFF,&H00FFFFFF,&H00000000,&H90000000,1,0,0,0,100,100,1,0,1,5,3,8,50,50,420,1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
Dialogue: 1,{ts(0)},{ts(3.0)},Tit,,0,0,0,,{{\\fad(150,300)}}IF YOU FEEL\\N{{\\c&H3FC8F5&}}FORGOTTEN{{\\c&HFFFFFF&}},\\NDON'T SCROLL PAST\\NTHIS
Dialogue: 1,{ts(fim_voz - 0.6)},{ts(T)},Fim,,0,0,0,,{{\\fad(400,0)}}ISAIAH 49
Dialogue: 1,{ts(fim_voz - 0.3)},{ts(T)},Fim2,,0,0,0,,{{\\fad(400,0)}}Follow the channel
"""
open("titulo_en.ass", "w").write(ass)
fc.append(f"[{pv}]subtitles=titulo_en.ass[vo]")
# 4) áudio: voz + piano (com ducking leve)
subprocess.run(["python3", "-I", "piano.py", "piano.wav", f"{T:.2f}"], check=True)
fc.append(f"[{n}:a]adelay={int(LEAD * 1000)},apad=whole_dur={T:.3f},aresample=48000,highpass=f=70,acompressor=threshold=-20dB:ratio=2.5:attack=8:release=150,loudnorm=I=-15:TP=-2,aformat=channel_layouts=stereo,asplit[va][vs]")
fc.append(f"[{n + 1}:a]aresample=48000,apad=whole_dur={T:.3f},loudnorm=I=-28:TP=-8[m]")
fc.append("[m][vs]sidechaincompress=threshold=0.03:ratio=3:attack=40:release=600[md]")
fc.append(f"[va][md]amix=inputs=2:duration=longest:normalize=0,atrim=0:{T:.3f},afade=t=out:st={T - 2.2:.3f}:d=2.2,loudnorm=I=-14:TP=-1.5:LRA=11[ao]")
inp += ["-i", "narr_en.wav", "-i", "piano.wav"]
subprocess.run(["ffmpeg", "-y", "-v", "error", *inp, "-filter_complex", ";".join(fc), "-map", "[vo]", "-map", "[ao]",
                "-c:v", "libx264", "-preset", "medium", "-crf", "20", "-pix_fmt", "yuv420p", "-r", "30",
                "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-movflags", "+faststart", "isaiah49-en-short.mp4"], check=True)
print("cenas começam em:", " ".join(f"{b:.2f}" for b in B), "| duração %.1f s" % T)
