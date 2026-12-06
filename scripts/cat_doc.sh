#!/bin/bash
# Cắt 1 đoạn footage ngang (16:9, mọi độ phân giải) thành dọc 1080x1920; khung cắt lia bám theo người.
# Dùng: cat_doc.sh <vao.mp4> <ra.mp4> <in_giây> <dài_giây> <c0> <c1> [<t_giữa> <c_giữa>]
#   c = tâm của người/điểm nhấn theo tỉ lệ bề ngang khung gốc (0 = mép trái, 1 = mép phải),
#   đo bằng ảnh có vạch 25/50/75% (xem SKILL.md). Có t_giữa/c_giữa thì lia 2 chặng: c0→c_giữa→c1.
set -e
IN=$1; OUT=$2; S=$3; D=$4; C0=$5; C1=$6; TM=$7; CM=$8
IFS=x read W H < <(ffprobe -v error -select_streams v:0 -show_entries stream=width,height -of csv=p=0:s=x "$IN")
CW=$(awk -v h=$H 'BEGIN{w=int(h*9/16); if(w%2)w--; print w}')
px(){ awk -v c=$1 -v W=$W -v cw=$CW 'BEGIN{x=c*W-cw/2; if(x<0)x=0; if(x>W-cw)x=W-cw; print x}'; }
X0=$(px $C0); X1=$(px $C1)
if [ -n "$TM" ]; then XM=$(px $CM); XE="if(lt(t,$TM),$X0+($XM-$X0)*t/$TM,$XM+($X1-$XM)*(t-$TM)/($D-$TM))"; else XE="$X0+($X1-$X0)*t/$D"; fi
ffmpeg -hide_banner -loglevel error -y -ss "$S" -t "$D" -i "$IN" -an \
  -vf "crop=$CW:$H:x='$XE':y=0,scale=1080:1920:flags=lanczos,fps=30" -c:v libx264 -crf 15 -preset fast -pix_fmt yuv420p "$OUT"
echo "Đã cắt dọc: $OUT"
