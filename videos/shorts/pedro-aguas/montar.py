# Short "Jesus acalma a tempestade" (Marcos 4:35-41), sem nenhum texto na tela — junta 8 clipes, encurta as pausas longas e evita cortes secos
# pausas > 0,6 s dentro de cada clipe viram ~0,3 s (fusão curta de 0,15 s); entre clipes, fusão de 0,35 s
import subprocess, glob, json, sys, numpy as np
FIM2 = sys.argv[1] if len(sys.argv) > 1 else 'Siga a página'
OUT = sys.argv[2] if len(sys.argv) > 2 else 'pedro-short.mp4'
TOPO = len(sys.argv) > 3 and sys.argv[3] == 'topo'   # versão Facebook: pergunta no topo nos 3 primeiros segundos
W = json.load(open("palavras.json"))
U = "/root/.claude/uploads/94a4c3e8-2639-5ba7-8b26-7b1b2821f111"
F = "/usr/share/fonts/opentype/inter/Inter-ExtraBold.otf"
CLIPS = ["b2f5be49", "6ca907db", "762d4bec", "1366563f", "85f67540", "a6c9e9fd", "b0a061b2", "ff99d13d"]
# ajustes manuais: início real da fala (clipe com música alta) e hesitações removidas
INICIO = {'b2f5be49': 3.3, '6ca907db': 2.6, '762d4bec': 1.05, '1366563f': 1.0, '85f67540': 0.4, 'b0a061b2': 0.4}
TIRAR = {'b2f5be49': [(4.85, 5.38)], '6ca907db': [(4.25, 4.58), (6.5, 6.83)], '762d4bec': [(4.57, 4.82), (5.24, 5.98), (7.35, 7.53)], '1366563f': [(2.65, 2.88), (4.45, 6.78)], '85f67540': [(1.55, 1.83), (2.85, 3.13), (5.5, 6.08), (7.05, 7.4)], 'a6c9e9fd': [(1.0, 1.18), (2.95, 5.63)], 'b0a061b2': [(4.5, 4.88), (5.75, 5.93), (6.92, 7.52)], 'ff99d13d': [(2.05, 3.18), (3.95, 4.18), (5.35, 5.83)]}
# cena 4: o mar acalma na imagem antes de Jesus falar -> usa só a parte da tempestade (0,2–4,4 s),
# esticada para durar a fala; a calmaria aparece na cena 5, em "o vento parou"
TEMPESTADE = {}
INTEIRO = set()
XM = 0.06
LIM, PAUSA, PRE, POS, XI, XC, HOLD = -34, 0.6, 0.08, 0.15, 0.15, 0.35, 1.0
def fala(path):
    raw = subprocess.run(["ffmpeg", "-v", "quiet", "-i", path, "-f", "s16le", "-ac", "1", "-ar", "16000", "-"], capture_output=True).stdout
    x = np.frombuffer(raw, np.int16).astype(np.float32) / 32768
    n = 800; dur = len(x) / 16000
    db = [20 * np.log10(np.sqrt((x[i*n:(i+1)*n] ** 2).mean()) + 1e-9) for i in range(len(x) // n)]
    on = [i * 0.05 for i, d in enumerate(db) if d > LIM]
    seg = []
    for t in on:
        if seg and t - seg[-1][1] < PAUSA: seg[-1][1] = t + 0.05
        else: seg.append([t, t + 0.05])
    return [[max(0, a - (PRE if i == 0 else POS)), min(dur, b + POS)] for i, (a, b) in enumerate(seg)], dur
pecas = []  # (arquivo, ini, fim, fusão com a anterior)
for c, k in enumerate(CLIPS):
    p = glob.glob(f"{U}/{k}-*.mp4")[0]
    seg, dur = fala(p)
    ws = W[k]
    seg = [s_ for s_ in seg if any(s_[0] <= (w[1] + w[2]) / 2 <= s_[1] for w in ws)]  # só trechos com fala
    seg[-1][1] = min(dur, ws[-1][2] + 0.30)  # respiro no fim do clipe
    seg = [[a, b, None] for a, b in seg]
    if k in INTEIRO: seg = [[seg[0][0], seg[-1][1], None]]
    if k in INICIO: seg[0][0] = INICIO[k]
    for a0, b0 in TIRAR.get(k, []):
        novo = []
        for a, b, m_ in seg:
            if a < a0 and b0 < b: novo += [[a, a0, m_], [b0, b, "m"]]
            else: novo.append([a, b, m_])
        seg = novo
    if k in TEMPESTADE:
        va, vb = TEMPESTADE[k]
        D = sum(b - a for a, b, _ in seg) - XI * (len(seg) - 1)
        ins = []; f2 = []
        for j, (a, b, _) in enumerate(seg):
            ins += ["-i", p]; f2.append(f"[{j}:a]atrim={a:.3f}:{b:.3f},asetpts=PTS-STARTPTS[s{j}]")
        cur = "s0"
        for j in range(1, len(seg)):
            f2.append(f"[{cur}][s{j}]acrossfade=d={XI}:c1=qsin:c2=qsin[c{j}]"); cur = f"c{j}"
        f2.append(f"[0:v]trim={va}:{vb},setpts=(PTS-STARTPTS)*{D / (vb - va):.4f},fps=30[vv]")
        subprocess.run(["ffmpeg", "-y", "-v", "error", *ins, "-filter_complex", ";".join(f2), "-map", "[vv]", "-map", f"[{cur}]",
                        "-c:v", "libx264", "-crf", "16", "-preset", "fast", "-c:a", "pcm_s16le", "-t", f"{D:.3f}", "cena4.mov"], check=True)
        pecas.append(("cena4.mov", 0.0, D, XC, k)); print("cena 4: fala %.2f s, tempestade esticada %.2fx" % (D, D / (vb - va)))
        continue
    for j, sg in enumerate(seg):
        a, b = sg[0], sg[1]; m = sg[2] if len(sg) > 2 else None
        pecas.append((p, a, b, 0 if not pecas else (XM if m == "m" else (XC if j == 0 else XI)), k))
inp, fc, offs, acc = [], [], [], 0
for i, (p, a, b, x, k) in enumerate(pecas):
    inp += ["-i", p]
    v = f"[{i}:v]trim={a:.3f}:{b:.3f},setpts=PTS-STARTPTS,scale=1080:1920:flags=lanczos,fps=30,setsar=1"
    au = f"[{i}:a]atrim={a:.3f}:{b:.3f},asetpts=PTS-STARTPTS,aresample=48000"
    if i == len(pecas) - 1:
        d = b - a; T = d + HOLD
        v += f",tpad=stop_mode=clone:stop_duration={HOLD},fade=t=out:st={T-0.8}:d=0.8"
        au += f",apad=pad_dur={HOLD},afade=t=out:st={d+1.0}:d=1.5"
    fc += [v + f"[v{i}]", au + f"[a{i}]"]
    off = acc - x if i else 0
    offs.append(off); acc = off + (b - a)
pv, pa = "v0", "a0"
for i in range(1, len(pecas)):
    x = pecas[i][3]
    fc.append(f"[{pv}][v{i}]xfade=transition=fade:duration={x}:offset={offs[i]:.3f}[xv{i}]")
    fc.append(f"[{pa}][a{i}]acrossfade=d={x}:c1=qsin:c2=qsin[xa{i}]")
    pv, pa = f"xv{i}", f"xa{i}"
if TOPO:
    open("gancho.ass", "w").write("""[Script Info]
ScriptType: v4.00+
PlayResX: 1080
PlayResY: 1920

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Tit,Inter ExtraBold,86,&H00FFFFFF,&H00FFFFFF,&H00000000,&H90000000,1,0,0,0,100,100,1,0,1,7,4,2,50,50,330,1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
Dialogue: 1,0:00:00.00,0:00:03.00,Tit,,0,0,0,,{\\fad(150,300)}POR QUE PEDRO AFUNDOU\\NSE JESUS ESTAVA\\N{\\c&H3FC8F5&}BEM NA FRENTE DELE?
""")
    fc.append(f"[{pv}]subtitles=gancho.ass[vs]"); pv = "vs"
fc.append(f"[{pa}]loudnorm=I=-14:TP=-1.5:LRA=11[ao]")
subprocess.run(["ffmpeg", "-y", "-v", "error", *inp, "-filter_complex", ";".join(fc), "-map", f"[{pv}]", "-map", "[ao]",
                "-c:v", "libx264", "-preset", "medium", "-crf", "20", "-pix_fmt", "yuv420p", "-r", "30",
                "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-movflags", "+faststart", OUT], check=True)
print("peças:", len(pecas), " duração %.1f s (original 80 s)" % (acc + HOLD))
for p, a, b, x, k in pecas: print(p.split('/')[-1][:8], "%.2f-%.2f" % (a, b))
