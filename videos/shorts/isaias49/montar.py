# Short "Deus não se esqueceu de você" (Isaías 49:14-16) — junta 8 clipes, encurta as pausas longas e evita cortes secos
# pausas > 0,6 s dentro de cada clipe viram ~0,3 s (fusão curta de 0,15 s); entre clipes, fusão de 0,35 s
import subprocess, glob, json, sys, numpy as np
FIM2 = sys.argv[1] if len(sys.argv) > 1 else 'Siga a página'
OUT = sys.argv[2] if len(sys.argv) > 2 else 'isaias49-short.mp4'
W = json.load(open("palavras.json"))
U = "/root/.claude/uploads/94a4c3e8-2639-5ba7-8b26-7b1b2821f111"
F = "/usr/share/fonts/opentype/inter/Inter-ExtraBold.otf"
CLIPS = ["f575c878", "7c873955", "63627221", "3d0894c9", "5ca856a5", "a778233f", "cdf1515e", "8a33b02f"]
# ajustes manuais: início real da fala (clipe com música alta) e hesitações removidas
INICIO = {"63627221": 1.80}
TIRAR = {"63627221": [(2.15, 2.55), (3.88, 4.25)],   # "E... a resposta", "foi... uma pergunta"
         "a778233f": [(4.68, 4.86), (5.22, 5.32)]}   # "você... nas... palmas" (engasgo)
XM = 0.06
LIM, PAUSA, PRE, POS, XI, XC, HOLD = -34, 0.6, 0.10, 0.22, 0.15, 0.35, 2.5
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
    seg[-1][1] = min(dur, ws[-1][2] + 0.45)  # respiro no fim do clipe
    seg = [[a, b, None] for a, b in seg]
    if k in INICIO: seg[0][0] = INICIO[k]
    for a0, b0 in TIRAR.get(k, []):
        novo = []
        for a, b, m_ in seg:
            if a < a0 and b0 < b: novo += [[a, a0, m_], [b0, b, "m"]]
            else: novo.append([a, b, m_])
        seg = novo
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
        v += (f",tpad=stop_mode=clone:stop_duration={HOLD}"
              f",drawtext=fontfile={F}:text='ISAÍAS 49':fontsize=110:fontcolor=white:borderw=6:bordercolor=black@0.7:x=(w-tw)/2:y=h*0.14:alpha='if(lt(t,{d-0.4}),0,min(1,(t-{d-0.4})/0.5))'"
              f",drawtext=fontfile={F}:text='{FIM2}':fontsize=64:fontcolor=white:borderw=4:bordercolor=black@0.7:x=(w-tw)/2:y=h*0.14+150:alpha='if(lt(t,{d-0.1}),0,min(1,(t-{d-0.1})/0.5))'"
              f",fade=t=out:st={T-0.6}:d=0.6")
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
# ---- título (3 s) + legenda (ASS) ----
def ts(t):
    t = max(0, t); return f"{int(t//3600)}:{int(t%3600//60):02d}:{t%60:05.2f}"
words, usadas = [], set()
for i, (p, a, b, x, k) in enumerate(pecas):
    for n, (w, s_, e) in enumerate(W[k]):
        if (k, n) not in usadas and e > a + 0.02 and s_ < b - 0.02:
            usadas.add((k, n))
            words.append([w, offs[i] + max(s_, a) - a, offs[i] + min(e, b) - a])
FRACAS = {"e", "de", "o", "a", "os", "as", "com", "do", "da", "num", "nos", "na", "no", "em", "que", "um", "uma", "se", "te", "me", "por", "para", "sem", "os", "nas", "das", "dos", "ao", "esse", "eu"}
sent, cur = [], []
for wd in words:
    cur.append(wd)
    if wd[0][-1] in ",.?!": sent.append(cur); cur = []
if cur: sent.append(cur)
def L(c): return len(" ".join(w[0] for w in c))
def parte(c):
    if L(c) <= 20: return [c]
    best = None
    for q in range(1, len(c)):
        pen = abs(L(c[:q]) - L(c[q:])) + (30 if c[q-1][0].lower() in FRACAS else 0) - (8 if c[q][0].lower() in ("e", "sem") else 0)
        if best is None or pen < best[0]: best = (pen, q)
    return parte(c[:best[1]]) + parte(c[best[1]:])
chunks = [q for c in sent for q in parte(c)]
ev = []
for j, c in enumerate(chunks):
    if c[-1][2] < 3.0: continue          # durante o título não há legenda
    st = max(c[0][1] - 0.05, 3.0); en = c[-1][2] + 0.35
    if j + 1 < len(chunks): en = min(en, chunks[j + 1][0][1] - 0.05)
    ev.append(f"Dialogue: 0,{ts(st)},{ts(en)},Leg,,0,0,0,,{' '.join(w[0] for w in c)}")
ev.append("Dialogue: 1,0:00:00.00,0:00:03.00,Tit,,0,0,0,,{\\fad(150,300)}SE VOCÊ SE SENTE\\N{\\c&H3FC8F5&}ESQUECIDO{\\c&HFFFFFF&},\\NNÃO PASSE ESTE VÍDEO")
open("legenda.ass", "w").write("""[Script Info]
ScriptType: v4.00+
PlayResX: 1080
PlayResY: 1920
WrapStyle: 0

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Leg,Inter,72,&H00FFFFFF,&H00FFFFFF,&H00000000,&H80000000,1,0,0,0,100,100,0,0,1,7,2,2,160,160,560,1
Style: Tit,Inter ExtraBold,88,&H00FFFFFF,&H00FFFFFF,&H00000000,&H90000000,1,0,0,0,100,100,1,0,1,7,4,8,50,50,1070,1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
""" + "\n".join(ev) + "\n")
fc.append(f"[{pv}]subtitles=legenda.ass[vs]"); pv = "vs"
fc.append(f"[{pa}]loudnorm=I=-14:TP=-1.5:LRA=11[ao]")
subprocess.run(["ffmpeg", "-y", "-v", "error", *inp, "-filter_complex", ";".join(fc), "-map", f"[{pv}]", "-map", "[ao]",
                "-c:v", "libx264", "-preset", "medium", "-crf", "20", "-pix_fmt", "yuv420p", "-r", "30",
                "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-movflags", "+faststart", OUT], check=True)
print("peças:", len(pecas), " duração %.1f s (original 80 s)" % (acc + HOLD))
for p, a, b, x, k in pecas: print(p.split('/')[-1][:8], "%.2f-%.2f" % (a, b))
