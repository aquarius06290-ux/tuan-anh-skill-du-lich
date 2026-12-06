#!/usr/bin/env python3
"""Tính thời lượng từng cảnh để mỗi cảnh mới VÀO HẲN đúng phách mạnh.

Trong edl.json, mỗi clip ghi "vao": <giây cảnh này hiện hẳn> (clip đầu: 0) và "fade" (độ dài hòa hình,
0.5 = 1 phách, 1.0 = 2 phách). Thêm "het": <giây kết thúc video> ở gốc edl. Chạy:

  python3 scripts/xep_canh.py du_an/edl.json [--bam du_an/nhip.json]

Script sẽ:
- (nếu có --bam) kéo mỗi "vao" về ô nhịp gần nhất trong nhip.json (từ do_nhip.py);
- tính "dur" = vao_kế_tiếp − (vao − fade), tức cảnh trước kết thúc đúng phách cảnh sau hiện hẳn;
- kiểm tra file nguồn đủ dài (in + dur), báo cảnh nào thiếu để cân màu lại đoạn dài hơn.
Ghi đè edl.json (giữ "vao" để sửa lại lần sau).
"""
import argparse, json, os, subprocess, sys


def dai(path):
    try:
        return float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", path],
                                    capture_output=True, text=True).stdout.strip())
    except ValueError:
        return None


def main():
    ap = argparse.ArgumentParser(); ap.add_argument("edl"); ap.add_argument("--bam")
    a = ap.parse_args()
    e = json.load(open(a.edl)); base = os.path.dirname(os.path.abspath(a.edl))
    cl = e["clips"]
    if "het" not in e or any("vao" not in c for c in cl):
        sys.exit('Mỗi clip cần "vao", và edl cần "het" (giây kết thúc video).')
    if a.bam:
        o = json.load(open(a.bam))["o_nhip"]
        for c in cl[1:]:
            g = min(o, key=lambda t: abs(t - c["vao"]))
            if abs(g - c["vao"]) > 0.01: print(f'  {c["src"]}: vào {c["vao"]} → bám ô nhịp {g}')
            c["vao"] = round(g, 3)
    loi = False
    for k, c in enumerate(cl):
        f = c.get("fade", 0) if k else 0
        if k: c["trans_in"] = c.get("trans_in", "fade"); c["fade"] = f
        start = c["vao"] - f
        end = cl[k + 1]["vao"] if k + 1 < len(cl) else e["het"]
        c["dur"] = round(end - start, 3)
        d = dai(os.path.join(base, c["src"]))
        can = c.get("in", 0) + c["dur"]
        ok = d is not None and d + 0.05 >= can
        loi |= not ok
        print(f'{c["src"]:28s} {start:7.2f} → {end:7.2f}  dài {c["dur"]:6.2f}  (nguồn {d if d else "?"}s){"" if ok else ("  ← KHÔNG THẤY FILE" if d is None else "  ← THIẾU, cân màu lại đoạn dài hơn")}')
    json.dump(e, open(a.edl, "w"), ensure_ascii=False, indent=1)
    print("Đã ghi", a.edl, "— CÒN CẢNH THIẾU NGUỒN HOẶC SAI ĐƯỜNG DẪN" if loi else "")


if __name__ == "__main__":
    main()
