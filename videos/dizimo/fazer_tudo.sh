#!/bin/bash
# Monta tudo do vídeo do dízimo: baixa do Pixabay, gera cartões/trilha, renderiza o vídeo, a thumbnail e o Reel.
# uso: bash fazer_tudo.sh        (precisa de PIXABAY_API_KEY válida; ~15 min com 4 núcleos)
set -e
cd "$(dirname "$0")"
python3 -c "import cv2, scipy" 2>/dev/null || pip install -q opencv-python-headless scipy
python3 -I baixar_pixabay.py
python3 -I baixar_pixabay.py normalizar v
python3 -I baixar_pixabay.py folha
python3 -I cartoes.py
[ -f audio/musica.wav ] || python3 -I musica.py audio/musica.wav 486
mkdir -p render && rm -f render/parte_*.mp4 render/curto_*.mp4
# vídeo do YouTube em 4 partes paralelas
python3 -I render.py parte 0 122 parte_0.mp4 > render/p0.log &
python3 -I render.py parte 122 244 parte_1.mp4 > render/p1.log &
python3 -I render.py parte 244 366 parte_2.mp4 > render/p2.log &
python3 -I render.py parte 366 485 parte_3.mp4 > render/p3.log &
wait
python3 -I render.py final
# Reel vertical
python3 -I cenas_curto.py
FIM=$(python3 -c "import cenas_curto; print(cenas_curto.FIM)")
CENAS=cenas_curto python3 -I render.py parte 0 "$FIM" curto_0.mp4
CENAS=cenas_curto python3 -I render.py final
python3 -I thumbnail.py
ls -la render/*.mp4 thumb-*.jpg
