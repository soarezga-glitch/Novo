# Short "João 1: o Verbo" — junta os 8 clipes (YouTube Create / Veo)
# cortes colados na fala + passagem suave (imagem funde 0,35 s; som da cena anterior abaixa, a próxima entra cheia)
import subprocess, glob
U = "/root/.claude/uploads/94a4c3e8-2639-5ba7-8b26-7b1b2821f111"
F = "/home/user/Novo/videos/novo-video/teste/fontes/merriweather.ttf"
CL = [("bf71a472", 1.0, 9.0),   # 1 João não começa em Belém
      ("34c419c9", 0.9, 8.8),   # 2 No princípio era o Verbo
      ("f71e8edc", 0.1, 9.8),   # 3 o bebê disse haja luz
      ("3786800f", 2.1, 9.6),   # 4 Eis o Cordeiro de Deus
      ("aa95b2e5", 0.1, 9.1),   # 5 o Verbo se fez carne
      ("cbf0dd10", 2.6, 7.4),   # 6 filhos de Deus
      ("7ae7f8d8", 0.5, 7.8),   # 7 Natanael debaixo da figueira
      ("c3b77c6e", 0.1, 7.6)]   # 8 final
X = 0.35; HOLD = 2.5
inp, fc = [], []
for i, (k, a, b) in enumerate(CL):
    inp += ["-i", glob.glob(f"{U}/{k}-*.mp4")[0]]
    v = f"[{i}:v]trim={a}:{b},setpts=PTS-STARTPTS,scale=1080:1920:flags=lanczos,fps=30,setsar=1"
    au = f"[{i}:a]atrim={a}:{b},asetpts=PTS-STARTPTS,aresample=48000"
    if i == len(CL) - 1:
        d = b - a; T = d + HOLD
        v += (f",tpad=stop_mode=clone:stop_duration={HOLD}"
              f",drawtext=fontfile={F}:text='JOÃO 1':fontsize=110:fontcolor=white:borderw=4:bordercolor=black@0.7:x=(w-tw)/2:y=h*0.14:alpha='if(lt(t,{d-0.6}),0,min(1,(t-{d-0.6})/0.5))'"
              f",drawtext=fontfile={F}:text='Vídeo completo no canal':fontsize=64:fontcolor=white:borderw=3:bordercolor=black@0.7:x=(w-tw)/2:y=h*0.14+160:alpha='if(lt(t,{d-0.3}),0,min(1,(t-{d-0.3})/0.5))'"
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
       "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-movflags", "+faststart", "joao1-short.mp4"]
subprocess.run(cmd, check=True)
print("duração esperada %.1f s" % acc)
