#!/bin/bash
# Short "Por que Deus mandou fazer uma COBRA?" — junta os 7 clipes do YouTube Create (Veo)
# cortes: fim de cada clipe logo depois da fala; cena 6 começa em 0,5 s; final congela 2,5 s com texto
U=/root/.claude/uploads/94a4c3e8-2639-5ba7-8b26-7b1b2821f111
ffmpeg -y -v error \
 -i $U/57678346-*.mp4 -i $U/e39a077c-*.mp4 -i $U/ca2204a1-*.mp4 -i $U/8365da71-*.mp4 \
 -i $U/a2469efe-*.mp4 -i $U/f8fa648c-*.mp4 -i $U/68807aad-*.mp4 -filter_complex "\
[0:v]trim=0:8.0,setpts=PTS-STARTPTS[v0];[0:a]atrim=0:8.0,asetpts=PTS-STARTPTS,afade=t=out:st=7.85:d=0.15[a0];\
[1:v]trim=0:6.4,setpts=PTS-STARTPTS[v1];[1:a]atrim=0:6.4,asetpts=PTS-STARTPTS,afade=t=in:d=0.05,afade=t=out:st=6.25:d=0.15[a1];\
[2:v]trim=0:10,setpts=PTS-STARTPTS[v2];[2:a]atrim=0:10,asetpts=PTS-STARTPTS,afade=t=in:d=0.05,afade=t=out:st=9.85:d=0.15[a2];\
[3:v]trim=0:10,setpts=PTS-STARTPTS[v3];[3:a]atrim=0:10,asetpts=PTS-STARTPTS,afade=t=in:d=0.05,afade=t=out:st=9.85:d=0.15[a3];\
[4:v]trim=0:8.0,setpts=PTS-STARTPTS[v4];[4:a]atrim=0:8.0,asetpts=PTS-STARTPTS,afade=t=in:d=0.05,afade=t=out:st=7.85:d=0.15[a4];\
[5:v]trim=0.5:8.0,setpts=PTS-STARTPTS[v5];[5:a]atrim=0.5:8.0,asetpts=PTS-STARTPTS,afade=t=in:d=0.05,afade=t=out:st=7.35:d=0.15[a5];\
[6:v]trim=0:10,setpts=PTS-STARTPTS,tpad=stop_mode=clone:stop_duration=2.5,\
drawtext=fontfile=/home/user/Novo/videos/numeros-21/fontes/cormorant.ttf:text='JOÃO 3\\:14':fontsize=120:fontcolor=white:borderw=4:bordercolor=black@0.7:x=(w-tw)/2:y=h*0.16:alpha='if(lt(t,9.4),0,min(1,(t-9.4)/0.5))',\
drawtext=fontfile=/home/user/Novo/videos/numeros-21/fontes/cormorant.ttf:text='Vídeo completo no canal':fontsize=78:fontcolor=white:borderw=3:bordercolor=black@0.7:x=(w-tw)/2:y=h*0.16+150:alpha='if(lt(t,9.7),0,min(1,(t-9.7)/0.5))',\
fade=t=out:st=11.9:d=0.6[v6];\
[6:a]atrim=0:10,asetpts=PTS-STARTPTS,afade=t=in:d=0.05,apad=pad_dur=2.5,afade=t=out:st=11.0:d=1.5[a6];\
[v0][a0][v1][a1][v2][a2][v3][a3][v4][a4][v5][a5][v6][a6]concat=n=7:v=1:a=1[v][a];\
[a]loudnorm=I=-14:TP=-1.5:LRA=11[ao]" \
 -map "[v]" -map "[ao]" -c:v libx264 -preset medium -crf 20 -pix_fmt yuv420p -r 30 \
 -c:a aac -b:a 192k -ar 48000 -movflags +faststart serpente-short.mp4
