#!/bin/bash
# junta os 2 áudios em inglês (Fish Audio) + piano calmo sintetizado, com ducking leve
set -e
U=/root/.claude/uploads/94a4c3e8-2639-5ba7-8b26-7b1b2821f111
ffmpeg -v error -y -i $U/6223291b-*.wav -i $U/64effd67-*.wav -filter_complex "[0:a]atrim=0:33.45,apad=pad_dur=0.6[a];[a][1:a]concat=n=2:v=0:a=1,aresample=48000[o]" -map "[o]" narracao.wav
python3 -I piano.py piano.wav 75.3
ffmpeg -v error -y -i narracao.wav -af "adelay=1200,apad=whole_dur=75.3" -ar 48000 narr_pad.wav
ffmpeg -v error -y -i narr_pad.wav -i piano.wav -filter_complex "[0:a]highpass=f=70,acompressor=threshold=-20dB:ratio=2.5:attack=8:release=150,loudnorm=I=-15:TP=-2,aformat=channel_layouts=stereo,asplit[v][vs];[1:a]aresample=48000,apad=whole_dur=75.3,loudnorm=I=-28:TP=-8[m];[m][vs]sidechaincompress=threshold=0.03:ratio=3:attack=40:release=600[md];[v][md]amix=inputs=2:duration=longest:normalize=0,atrim=0:75.3,afade=t=out:st=72.8:d=2.5,loudnorm=I=-14:TP=-1.5:LRA=11[o]" -map "[o]" -ar 48000 bloodflow-english.wav
ffmpeg -v error -y -i bloodflow-english.wav -b:a 192k bloodflow-english.mp3
