#!/usr/bin/env python3
"""Cân màu đồng đều: đo một đoạn footage rồi kéo về cùng chuẩn sáng, cân bằng trắng và độ đậm màu,
sau đó (tuỳ chọn) cắt khung dọc. Dùng TRƯỚC grade.sh để mọi cảnh có cùng điểm xuất phát,
rồi chạy grade.sh với CÙNG preset và CÙNG cường độ cho tất cả cảnh của một video.

Dùng:
  can_mau.py <vao.mp4> <ra.mp4> --in 12.5 --dur 8 [--khung 16:9|9:16] [--tam c0,c1[,t_giua,c_giua] | --tam t:c,t:c,...]
  --khung 16:9 : xuất 1920x1080 (mặc định).  9:16 : cắt dọc 1080x1920 lia theo --tam (như cat_doc.sh).
  In ra số đo trước/sau để ghi vào báo cáo.
"""
import os, argparse, json, re, subprocess, sys

T_LO, T_HI = 52.0, 205.0      # luma phân vị 10% / 90% mục tiêu (thang 0-255)
T_U, T_V = 123.5, 127.3        # cân bằng trắng mục tiêu (hơi mát, giữ trời xanh)
T_SAT, K_MIN, K_MAX = 10.5, 0.6, 1.5   # độ đậm màu mục tiêu; giảm tối đa (footage điện thoại nắng gắt) / tăng tối đa


def stats(src, start, dur):
    cmd = ["ffmpeg", "-nostdin", "-hide_banner", "-ss", str(start), "-t", str(dur), "-i", src,
           "-vf", "fps=2,scale=480:-2,signalstats,metadata=print", "-an", "-f", "null", "-"]
    out = subprocess.run(cmd, capture_output=True, text=True).stderr
    def avg(k):
        v = [float(x) for x in re.findall(rf"lavfi\.signalstats\.{k}=([\d.]+)", out)]
        return sum(v) / max(1, len(v))
    return {k: round(avg(k), 2) for k in ("YLOW", "YHIGH", "YAVG", "UAVG", "VAVG", "SATAVG")}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("src"); ap.add_argument("out")
    ap.add_argument("--in", dest="start", type=float, default=0)
    ap.add_argument("--dur", type=float, required=True)
    ap.add_argument("--khung", default="16:9")
    ap.add_argument("--tam", default="0.5,0.5")
    ap.add_argument("--theo", help="lấy số đo màu từ đoạn khác cùng clip: 'giay_bat_dau,thoi_luong' (cảnh nhiều nước/lá làm lệch số đo)")
    a = ap.parse_args()

    s = stats(a.src, *(map(float, a.theo.split(","))) if a.theo else (a.start, a.dur))
    lo, hi = s["YLOW"], max(s["YHIGH"], s["YLOW"] + 20)
    gain = (T_HI - T_LO) / (hi - lo)
    du, dv = T_U - s["UAVG"], T_V - s["VAVG"]
    k = min(K_MAX, max(K_MIN if s["SATAVG"] > T_SAT * 1.4 else 1.0, T_SAT / max(s["SATAVG"], 0.1)))
    norm = (f"lutyuv=y='clip((val-{lo:.1f})*{gain:.4f}+{T_LO},0,255)'"
            f":u='clip((val-128+{du:.2f})*{k:.3f}+128,0,255)'"
            f":v='clip((val-128+{dv:.2f})*{k:.3f}+128,0,255)'")

    w, h = map(int, subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries",
                                    "stream=width,height", "-of", "csv=p=0:s=x", a.src],
                                   capture_output=True, text=True).stdout.split()[0].split("x")[:2])
    if a.khung == "9:16":
        cw = int(h * 9 / 16) // 2 * 2
        px = lambda c: min(max(c * w - cw / 2, 0), w - cw)
        if ":" in a.tam:   # nhiều mốc "t:c,t:c,..." (giây trong đoạn : tâm 0..1), nội suy tuyến tính
            pts = [tuple(float(v) for v in x.split(":")) for x in a.tam.split(",")]
            xe = f"{px(pts[-1][1]):.1f}"
            for (ta, ca), (tb, cb) in reversed(list(zip(pts, pts[1:]))):
                xa, xb = px(ca), px(cb)
                xe = f"if(lt(t,{tb}),{xa:.1f}+({xb - xa:.1f})*(t-{ta})/{tb - ta},{xe})"
            xe = f"if(lt(t,{pts[0][0]}),{px(pts[0][1]):.1f},{xe})"
            t = None
        else:
            t = [float(x) for x in a.tam.split(",")]
            x0, x1 = px(t[0]), px(t[1])
        if t is None:
            pass
        elif len(t) == 4:
            tm, xm = t[2], px(t[3])
            xe = f"if(lt(t,{tm}),{x0}+({xm}-{x0})*t/{tm},{xm}+({x1}-{xm})*(t-{tm})/({a.dur}-{tm}))"
        else:
            xe = f"{x0}+({x1}-{x0})*t/{a.dur}"
        geo = f"crop={cw}:{h}:x='{xe}':y=0,scale=1080:1920:flags=lanczos"
    else:
        geo = "scale=1920:1080:flags=lanczos"

    os.makedirs(os.path.dirname(os.path.abspath(a.out)), exist_ok=True)
    vf = f"{geo},{norm},fps=30"
    subprocess.run(["ffmpeg", "-nostdin", "-hide_banner", "-loglevel", "error", "-y", "-ss", str(a.start), "-t",
                    str(a.dur), "-i", a.src, "-an", "-vf", vf, "-c:v", "libx264", "-crf", "14", "-preset", "fast",
                    "-pix_fmt", "yuv420p", a.out], check=True)
    print(json.dumps({"ra": a.out, "truoc": s, "chinh": {"gain": round(gain, 3), "du": round(du, 2),
                      "dv": round(dv, 2), "k_mau": round(k, 3)}}, ensure_ascii=False))


if __name__ == "__main__":
    main()
