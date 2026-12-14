# Short "A mulher que tocou no manto" (Marcos 5) — versão Facebook
# título nos primeiros segundos + legenda embaixo + cortes colados na fala com fusão suave
import subprocess, glob, json, sys
U = "/root/.claude/uploads/94a4c3e8-2639-5ba7-8b26-7b1b2821f111"
FIM2 = sys.argv[1] if len(sys.argv) > 1 else "Siga a página"
OUT = sys.argv[2] if len(sys.argv) > 2 else "marcos5-facebook.mp4"
LIMPO = len(sys.argv) > 3 and sys.argv[3] == "limpo"   # sem título, sem legenda, sem texto final
W = json.load(open("palavras.json"))
# (clipe, início, fim, fusão com o anterior)
CL = [("ead4d3c2", 2.10, 7.60, 0),     # 1 Por que Jesus parou... (pausa inicial cortada)
      ("91195dbd", 0.00, 9.55, 0.35),  # 2 hemorragia há 12 anos
      ("a4fe3194", 0.00, 8.50, 0.35),  # 3 se eu apenas tocar... e tocou
      ("b21744a6", 1.70, 9.10, 0.35),  # 4 o sangramento parou
      ("49268edb", 0.00, 9.60, 0.35),  # 5 quem me tocou?
      ("533c2e79", 0.00, 9.90, 0.35),  # 6 ela se ajoelhou
      ("31011603", 0.00, 9.95, 0.35),  # 7 filha, a tua fé te salvou
      ("a52c18b5", 0.00, 2.64, 0.35),  # 8a ...tocar em Jesus hoje
      ("a52c18b5", 3.40, 9.95, 0.10)]  # 8b comenta aqui (sem o "e hoje" repetido)
HOLD = 1.0 if LIMPO else 2.5
inp, fc, offs = [], [], []
acc = 0
for i, (k, a, b, x) in enumerate(CL):
    inp += ["-i", glob.glob(f"{U}/{k}-*.mp4")[0]]
    v = f"[{i}:v]trim={a}:{b},setpts=PTS-STARTPTS,scale=1080:1920:flags=lanczos,fps=30,setsar=1"
    au = f"[{i}:a]atrim={a}:{b},asetpts=PTS-STARTPTS,aresample=48000"
    if i == len(CL) - 1:
        d = b - a; T = d + HOLD
        v += f",tpad=stop_mode=clone:stop_duration={HOLD},fade=t=out:st={T-0.6}:d=0.6"
        au += f",apad=pad_dur={HOLD},afade=t=out:st={d+1.0}:d=1.5"
    fc += [v + f"[v{i}]", au + f"[a{i}]"]
    off = acc - x if i else 0
    offs.append(off)
    acc = off + (b - a)
total = acc + HOLD
pv, pa = "v0", "a0"
for i in range(1, len(CL)):
    x = CL[i][3]
    fc.append(f"[{pv}][v{i}]xfade=transition=fade:duration={x}:offset={offs[i]:.3f}[xv{i}]")
    fc.append(f"[{pa}][a{i}]acrossfade=d={x}:c1=qsin:c2=nofade[xa{i}]")
    pv, pa = f"xv{i}", f"xa{i}"

# ---- legenda (ASS) ----
def ts(t):
    t = max(0, t); h = int(t // 3600); m = int(t % 3600 // 60); s = t % 60
    return f"{h}:{m:02d}:{s:05.2f}"
FIX = {"hoje": "hoje,"}
words = []
for i, (k, a, b, x) in enumerate(CL):
    if i == 0: continue                      # a pergunta do clipe 1 já está no título
    for w, s, e in W[k]:
        if e > a + 0.05 and s < b - 0.1:
            words.append([FIX.get(w, w) if k == "a52c18b5" else w, offs[i] + max(s, a) - a, offs[i] + e - a])
FRACAS = {"e", "de", "o", "a", "os", "as", "com", "do", "da", "num", "nos", "na", "no", "em", "que", "um", "uma", "se", "te", "me"}
sent, cur = [], []
for wd in words:
    cur.append(wd)
    if wd[0][-1] in ",.?!": sent.append(cur); cur = []
if cur: sent.append(cur)
def L(c): return len(" ".join(w[0] for w in c))
def parte(c):
    if L(c) <= 24: return [c]
    best = None
    for k in range(1, len(c)):
        pen = abs(L(c[:k]) - L(c[k:])) + (30 if c[k-1][0].lower() in FRACAS else 0)
        if best is None or pen < best[0]: best = (pen, k)
    k = best[1]
    return parte(c[:k]) + parte(c[k:])
chunks = [p for c in sent for p in parte(c)]
ev = []
for j, c in enumerate(chunks):
    st = c[0][1] - 0.05
    en = c[-1][2] + 0.35
    if j + 1 < len(chunks): en = min(en, chunks[j + 1][0][1] - 0.05)
    ev.append(f"Dialogue: 0,{ts(st)},{ts(en)},Leg,,0,0,0,,{' '.join(w[0] for w in c)}")
d1 = CL[0][2] - CL[0][1]
ev.append(f"Dialogue: 1,{ts(0)},{ts(3.0)},Tit,,0,0,0,,{{\\fad(150,300)}}POR QUE JESUS PAROU\\NTUDO POR CAUSA DE\\N{{\\c&H3FC8F5&}}UM TOQUE?")
ev.append(f"Dialogue: 1,{ts(0.3)},{ts(3.0)},Ref,,0,0,0,,{{\\fad(300,300)}}MARCOS 5")
fe = offs[-1] + CL[-1][2] - CL[-1][1]
ev.append(f"Dialogue: 1,{ts(fe-0.6)},{ts(total)},TitFim,,0,0,0,,{{\\fad(400,0)}}MARCOS 5")
ev.append(f"Dialogue: 1,{ts(fe-0.3)},{ts(total)},RefFim,,0,0,0,,{{\\fad(400,0)}}{FIM2}")
ass = """[Script Info]
ScriptType: v4.00+
PlayResX: 1080
PlayResY: 1920
WrapStyle: 0

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Leg,Inter,76,&H00FFFFFF,&H00FFFFFF,&H00000000,&H80000000,1,0,0,0,100,100,0,0,1,7,2,2,60,60,250,1
Style: Tit,Inter ExtraBold,76,&H00FFFFFF,&H00FFFFFF,&H00000000,&H90000000,1,0,0,0,100,100,1,0,1,7,4,2,60,60,235,1
Style: Ref,Inter,52,&H00FFFFFF,&H00FFFFFF,&H00000000,&H80000000,1,0,0,0,100,100,4,0,1,5,2,2,60,60,170,1
Style: TitFim,Inter ExtraBold,104,&H00FFFFFF,&H00FFFFFF,&H00000000,&H90000000,1,0,0,0,100,100,1,0,1,7,4,8,60,60,250,1
Style: RefFim,Inter,62,&H00FFFFFF,&H00FFFFFF,&H00000000,&H80000000,1,0,0,0,100,100,4,0,1,5,2,8,60,60,400,1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
""" + "\n".join(ev) + "\n"
if not LIMPO: open("legenda.ass", "w").write(ass)
fc.append(f"[{pv}]null[vo]" if LIMPO else f"[{pv}]subtitles=legenda.ass[vo]")
fc.append(f"[{pa}]loudnorm=I=-14:TP=-1.5:LRA=11[ao]")
cmd = ["ffmpeg", "-y", "-v", "error", *inp, "-filter_complex", ";".join(fc), "-map", "[vo]", "-map", "[ao]",
       "-c:v", "libx264", "-preset", "medium", "-crf", "20", "-pix_fmt", "yuv420p", "-r", "30",
       "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-movflags", "+faststart", OUT]
subprocess.run(cmd, check=True)
print("duração %.1f s" % total)
