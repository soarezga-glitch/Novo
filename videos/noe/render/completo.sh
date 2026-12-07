cd /home/user/Novo/videos/noe/render
while pgrep -f "render.py.*noe\|musica_antiga.py audio/trilha.wav 1768\|prevlista" >/dev/null || [ ! -f ../audio/mix.wav ] || pgrep -f "audio/mix.wav" >/dev/null; do sleep 15; done
bash rodar.sh 0 1763.5 full > /dev/null && grep -il "error\|traceback" fulllog*.txt
ffmpeg -y -loglevel error -f concat -safe 0 -i fulllista.txt -i ../audio/mix.wav -map 0:v -map 1:a -c:v libx264 -preset medium -crf 26 -maxrate 2.3M -bufsize 5M -pix_fmt yuv420p -c:a aac -b:a 160k -shortest -movflags +faststart noe-final.mp4 && ffmpeg -y -loglevel error -i noe-final.mp4 -vf scale=1280:720 -c:v libx264 -preset medium -b:v 210k -c:a aac -b:a 64k -movflags +faststart noe-celular.mp4 && ls -la noe-*.mp4 && ffprobe -v error -show_entries format=duration -of csv=p=0 noe-celular.mp4
