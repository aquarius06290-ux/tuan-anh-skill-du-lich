#!/bin/bash
# Soát footage thô trước khi dựng: thông số, điểm cắt cảnh, bảng hình 1 khung/giây, (tuỳ chọn) chép lời nói.
# Dùng: prep.sh <thu_muc_footage> [--noi]   (--noi: chép lời các clip có tiếng nói bằng faster-whisper)
set -e
DIR="${1:?Dùng: prep.sh <thu_muc_footage> [--noi]}"; OUT="$DIR/_soat"; mkdir -p "$OUT"
WHISPER=~/.venvs/faster-whisper/bin/python
echo "file | thời lượng | khung | fps | có tiếng | điểm cắt (giây)" > "$OUT/tong_hop.txt"
shopt -s nullglob nocaseglob
for f in "$DIR"/*.{mp4,mov,m4v,insv,mkv}; do
  b=$(basename "$f"); n="${b%.*}"
  d=$(ffprobe -v error -show_entries format=duration -of csv=p=0 "$f" | xargs printf "%.1f")
  wh=$(ffprobe -v error -select_streams v:0 -show_entries stream=width,height,r_frame_rate -of csv=p=0 "$f")
  au=$(ffprobe -v error -select_streams a -show_entries stream=codec_type -of csv=p=0 "$f" | head -1)
  cuts=$(ffmpeg -hide_banner -i "$f" -vf "select='gt(scene,0.3)',showinfo" -an -f null - 2>&1 | grep -o 'pts_time:[0-9.]*' | cut -d: -f2 | xargs printf "%.1f " 2>/dev/null)
  echo "$b | ${d}s | $wh | ${au:-không} | $cuts" >> "$OUT/tong_hop.txt"
  ffmpeg -hide_banner -loglevel error -y -i "$f" -vf "fps=1,scale=220:-1,tile=8x5:padding=4:color=white" -frames:v 1 "$OUT/$n.jpg"
  if [ "$2" = "--noi" ] && [ -n "$au" ] && [ -x "$WHISPER" ]; then
    ffmpeg -hide_banner -loglevel error -y -i "$f" -vn -ac 1 -ar 16000 "$OUT/$n.wav"
    "$WHISPER" -I -c "
from faster_whisper import WhisperModel
m=WhisperModel('small',device='cpu',compute_type='int8')
s,_=m.transcribe('$OUT/$n.wav',language='vi',vad_filter=True)
open('$OUT/$n.loi.txt','w').write('\n'.join(f'{x.start:5.1f}-{x.end:5.1f} {x.text.strip()}' for x in s))
" 2>/dev/null; rm -f "$OUT/$n.wav"
  fi
done
echo "Xong. Xem $OUT/tong_hop.txt và các ảnh bảng hình $OUT/*.jpg"
