#!/bin/sh
cd "$(dirname "$0")"
cat durs_all.txt | xargs -P $(nproc) -n 2 sh -c '[ -s clip_$0.mp4 ] || python3 -I whiteboard.py ../imagens/cena$0.png mao_nova.png clip_$0.mp4 $1 --zoom 1.05 > /dev/null 2>&1'
ls clip_*.mp4 | wc -l
