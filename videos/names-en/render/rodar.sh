# renderiza a versão em inglês em 4 partes e monta o final (narração + trilha)
cd /home/user/Novo/videos/names-en/edicao
export PROJ=$PWD MAO=$PWD/mao_lapis.png
A=0; B=1341.5; S=$(python3 -c "print(($B-$A)/4)")
for i in 0 1 2 3; do
  I=$(python3 -c "print($A+$i*$S)"); F=$(python3 -c "print($A+($i+1)*$S)")
  python3 -I /home/user/Novo/videos/jefte/edicao/render.py $I $F ../render/p$i.mp4 > ../render/log$i.txt 2>&1 &
done; wait
cd ../render; printf "file p0.mp4\nfile p1.mp4\nfile p2.mp4\nfile p3.mp4\n" > lista.txt
cd ../audio
ffmpeg -y -loglevel error -i narracao.mp3 -t 1342 -i ../../nomes/audio/trilha.wav -filter_complex "[0:a]highpass=f=70,acompressor=threshold=-20dB:ratio=2.5:attack=10:release=150:makeup=2,loudnorm=I=-15:TP=-2:LRA=9,aresample=48000,pan=stereo|c0=c0|c1=c0[v];[1:a]loudnorm=I=-29:TP=-8:LRA=11,aresample=48000,afade=t=out:st=1336:d=5[m];[v][m]amix=inputs=2:duration=first:normalize=0,loudnorm=I=-14:TP=-1.5:LRA=11[o]" -map "[o]" -ar 48000 -c:a pcm_s16le mix.wav
cd ../render
ffmpeg -y -loglevel error -f concat -safe 0 -i lista.txt -i ../audio/mix.wav -map 0:v -map 1:a -c:v libx264 -preset medium -crf 26 -maxrate 2.3M -bufsize 5M -pix_fmt yuv420p -c:a aac -b:a 160k -shortest -movflags +faststart names-en-final.mp4
ffmpeg -y -loglevel error -i names-en-final.mp4 -vf scale=1280:720 -c:v libx264 -preset medium -b:v 220k -c:a aac -b:a 64k -movflags +faststart names-en-celular.mp4
ls -la names-en-final.mp4 names-en-celular.mp4; echo FIM
