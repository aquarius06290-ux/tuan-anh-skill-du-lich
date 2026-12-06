#!/usr/bin/env bash
# Đổi clip iPhone HDR (HLG/Dolby Vision) sang SDR bt709 trước khi cân màu, để màu không bạc.
#   scripts/hdr_sang_sdr.sh IMG_6963.MOV moi/IMG_6963_sdr.mp4
# - Dùng VideoToolbox (ffmpeg Homebrew trên máy không có zscale). Clip không phải HDR thì chỉ chuyển mã.
# - Giữ tiếng (cần cho đoạn nói vào máy), giữ tỉ lệ khung, cạnh dài 1920.
# - Clip quay dọc (có góc xoay) được xoay thẳng sau khi đổi màu.
set -euo pipefail
in="$1"; out="$2"; mkdir -p "$(dirname "$out")"
val(){ ffprobe -v error -select_streams v:0 -show_entries "$1" -of default=nw=1:nk=1 "$in" | head -1 | tr -d ', '; }
tr=$(val stream=color_transfer || true)
W=$(val stream=width); H=$(val stream=height)
rot=$(val stream_side_data=rotation || true); rot=${rot:-0}
read -r w h <<< "$(python3 -c "W,H=$W,$H;s=1920/max(W,H);print(int(W*s)//2*2,int(H*s)//2*2)")"
case "$rot" in -90|270) xoay=",transpose=1" ;; 90|-270) xoay=",transpose=2" ;; 180|-180) xoay=",hflip,vflip" ;; *) xoay="" ;; esac
am=(-an); if ffprobe -v error -select_streams a -show_entries stream=index -of csv=p=0 "$in" | grep -q .; then am=(-map 0:a:0 -c:a aac -b:a 192k); fi
if [[ "$tr" == "arib-std-b67" || "$tr" == "smpte2084" ]]; then
  ffmpeg -nostdin -hide_banner -loglevel error -y -noautorotate -hwaccel videotoolbox -hwaccel_output_format videotoolbox_vld -i "$in" \
    -vf "scale_vt=w=$w:h=$h:color_matrix=bt709:color_primaries=bt709:color_transfer=bt709,hwdownload,format=p010le,format=yuv420p$xoay" \
    -map 0:v:0 "${am[@]}" -c:v libx264 -crf 14 -preset fast -metadata:s:v:0 rotate=0 "$out"
  echo "HDR ($tr) → SDR: $out (khung ${w}x${h}, xoay $rot)"
else
  ffmpeg -nostdin -hide_banner -loglevel error -y -i "$in" -map 0:v:0 "${am[@]}" -vf "scale='if(gt(iw,ih),1920,-2)':'if(gt(iw,ih),-2,1920)'" \
    -c:v libx264 -crf 14 -preset fast -pix_fmt yuv420p "$out"
  echo "Không phải HDR ($tr), đã chuyển mã: $out"
fi
