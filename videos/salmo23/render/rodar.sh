# uso: bash rodar.sh INI FIM PREFIXO   (renderiza em 4 partes paralelas)
cd /home/user/Novo/videos/salmo23/edicao
export PROJ=$PWD MAO=$PWD/mao_lapis.png
A=$1; B=$2; P=$3; S=$(python3 -c "print(($B-$A)/4)")
for i in 0 1 2 3; do
  I=$(python3 -c "print($A+$i*$S)"); F=$(python3 -c "print($A+($i+1)*$S)")
  python3 -I /home/user/Novo/videos/jefte/edicao/render.py $I $F ../render/${P}$i.mp4 > ../render/${P}log$i.txt 2>&1 &
done; wait
cd ../render; printf "file ${P}0.mp4\nfile ${P}1.mp4\nfile ${P}2.mp4\nfile ${P}3.mp4\n" > ${P}lista.txt
echo FIM
