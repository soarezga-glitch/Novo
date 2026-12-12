# Short "Jesus chorou (João 11, Lázaro)" — junta os 8 clipes (YouTube Create / Veo)
# cortes colados na fala + passagem suave (imagem funde 0,35 s; som da cena anterior abaixa, a próxima entra cheia)
import subprocess, glob
U = "/root/.claude/uploads/94a4c3e8-2639-5ba7-8b26-7b1b2821f111"
F = "/home/user/Novo/videos/novo-video/teste/fontes/merriweather.ttf"
CL = [("d8c5773a", 0.85, 8.0),  # 1 Por que Jesus chorou diante do túmulo
      ("33a7cebc", 0.0, 9.95),  # 2 João 11: Jesus chorou
      ("5cfb954c", 0.0, 9.95),  # 3 Marta: se estivesses aqui
      ("0a0b4b06", 0.0, 9.9),   # 4 chorou porque sentiu a dor dela
      ("c4765962", 0.0, 9.45),  # 5 Lázaro, vem para fora
      ("09e24c22", 0.6, 9.1),   # 6 o mesmo Jesus que chora com você
      ("b35dfc25", 0.0, 8.9),   # 7 não é um deus distante
      ("e6edfa45", 0.5, 8.95)]  # 8 comenta + segue o canal
X = 0.35; HOLD = 2.5
inp, fc = [], []
for i, (k, a, b) in enumerate(CL):
    inp += ["-i", glob.glob(f"{U}/{k}-*.mp4")[0]]
    v = f"[{i}:v]trim={a}:{b},setpts=PTS-STARTPTS,scale=1080:1920:flags=lanczos,fps=30,setsar=1"
    au = f"[{i}:a]atrim={a}:{b},asetpts=PTS-STARTPTS,aresample=48000"
    if i == len(CL) - 1:
        d = b - a; T = d + HOLD
        v += (f",tpad=stop_mode=clone:stop_duration={HOLD}"
              f",drawtext=fontfile={F}:text='JOÃO 11':fontsize=110:fontcolor=white:borderw=4:bordercolor=black@0.7:x=(w-tw)/2:y=h*0.14:alpha='if(lt(t,{d-0.6}),0,min(1,(t-{d-0.6})/0.5))'"
              f",drawtext=fontfile={F}:text='Siga o canal':fontsize=64:fontcolor=white:borderw=3:bordercolor=black@0.7:x=(w-tw)/2:y=h*0.14+160:alpha='if(lt(t,{d-0.3}),0,min(1,(t-{d-0.3})/0.5))'"
              f",fade=t=out:st={T-0.6}:d=0.6")
        au += f",apad=pad_dur={HOLD},afade=t=out:st={d+1.0}:d=1.5"
    fc += [v + f"[v{i}]", au + f"[a{i}]"]
acc = CL[0][2] - CL[0][1]
pv, pa = "v0", "a0"
for i in range(1, len(CL)):
    off = acc - X
    fc.append(f"[{pv}][v{i}]xfade=transition=fade:duration={X}:offset={off:.3f}[xv{i}]")
    fc.append(f"[{pa}][a{i}]acrossfade=d={X}:c1=qsin:c2=nofade[xa{i}]")
    pv, pa = f"xv{i}", f"xa{i}"
    acc = off + (CL[i][2] - CL[i][1]) + (HOLD if i == len(CL) - 1 else 0)
fc.append(f"[{pa}]loudnorm=I=-14:TP=-1.5:LRA=11[ao]")
cmd = ["ffmpeg", "-y", "-v", "error", *inp, "-filter_complex", ";".join(fc), "-map", f"[{pv}]", "-map", "[ao]",
       "-c:v", "libx264", "-preset", "medium", "-crf", "20", "-pix_fmt", "yuv420p", "-r", "30",
       "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-movflags", "+faststart", "lazaro-short.mp4"]
subprocess.run(cmd, check=True)
print("duração esperada %.1f s" % acc)
