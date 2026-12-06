#!/usr/bin/env bash
# Ghép các đoạn của một bài nhạc thành nhạc nền đúng độ dài, nối acrossfade 0.2s, mờ dần ở cuối.
#   scripts/ghep_nhac.sh bai.mp3 ra.m4a "0:82.54,90.37:112.75,183.05:236.8" [mo_cuoi=3.1]
# Mỗi đoạn "bat_dau:ket_thuc" (giây). Điểm nối lấy từ scripts/tim_diem_noi.py: đoạn trước kết thúc
# ở X+0.1, đoạn sau bắt đầu ở Y-0.1 để tâm đoạn hòa 0.2s rơi đúng X→Y.
# In ra độ dài file và bảng dời mốc: mốc trong bài gốc → mốc trong nhạc nền mới.
set -euo pipefail
in="$1"; out="$2"; segs="$3"; fo="${4:-3.1}"
IFS=',' read -ra S <<< "$segs"
n=${#S[@]}; fc=""; tot=0; X=0.2
for i in "${!S[@]}"; do
  a="${S[$i]%%:*}"; b="${S[$i]##*:}"
  fc+="[0:a]atrim=${a}:${b},asetpts=PTS-STARTPTS[s$i];"
  len=$(python3 -c "print($b-$a)")
  if [ "$i" -eq 0 ]; then off=$(python3 -c "print(-$a)"); else off=$(python3 -c "print($tot-$X-$a)"); fi
  printf "  đoạn %d: gốc %s–%s  → nền %.2f–%.2f (mốc nền = mốc gốc %+.2f)\n" "$i" "$a" "$b" \
    "$(python3 -c "print($a+$off)")" "$(python3 -c "print($b+$off)")" "$off"
  if [ "$i" -eq 0 ]; then tot=$len; else tot=$(python3 -c "print($tot+$len-$X)"); fi
done
prev="s0"
for ((i=1;i<n;i++)); do fc+="[$prev][s$i]acrossfade=d=$X:c1=tri:c2=tri[j$i];"; prev="j$i"; done
st=$(python3 -c "print(round($tot-$fo,3))")
fc+="[$prev]afade=t=out:st=${st}:d=${fo}[o]"
ffmpeg -nostdin -hide_banner -loglevel error -y -i "$in" -vn -filter_complex "$fc" -map "[o]" -c:a aac -b:a 256k "$out"
echo "Đã ghi $out — dài $(ffprobe -v error -show_entries format=duration -of csv=p=0 "$out") giây"
