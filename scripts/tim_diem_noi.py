#!/usr/bin/env python3
"""Tìm chỗ nối nhạc liền mạch (bỏ bớt hoặc lặp lại một đoạn đúng N ô nhịp).

Ý tưởng: nhảy từ X sang Y = X + D sẽ không nghe ra nếu nhịp trống (spectral flux)
ngay trước X giống ngay trước Y, và ngay sau X giống ngay sau Y.

Cách dùng (cần numpy: ~/.venvs/faster-whisper/bin/python3):
  # bỏ 4 ô nhịp trong đoạn dạo đàn 67–90 giây (D tự tính từ chu kỳ phách)
  $PY -I scripts/tim_diem_noi.py bai.mp3 --tu 67 --den 90 --o-nhip 4
  # nối từ đâu đó trong 100–108 sang đúng điểm 112.75 (vd. bỏ nửa câu, vào thẳng điệp khúc)
  $PY -I scripts/tim_diem_noi.py bai.mp3 --tu 100 --den 108 --toi 112.75

Điểm số ≥ 0.65 là liền; dưới 0.4 là dễ nghe ra. Kết quả là cặp (X, Y): đoạn nhạc mới =
[0:X+0.1] + [Y-0.1:...] nối bằng acrossfade 0.2s (dùng scripts/ghep_nhac.sh), mọi thứ sau
điểm nối lùi đúng Y−X giây.
"""
import argparse, subprocess, sys

try:
    import numpy as np
except ImportError:
    sys.exit("Thiếu numpy. Chạy bằng: ~/.venvs/faster-whisper/bin/python3 -I scripts/tim_diem_noi.py ...")

SR, HOP, N = 22050, 110, 1024


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("nhac"); ap.add_argument("--tu", type=float, required=True); ap.add_argument("--den", type=float, required=True)
    g = ap.add_mutually_exclusive_group(required=True)
    g.add_argument("--o-nhip", type=int, help="số ô nhịp muốn bỏ/lặp (thường 4)")
    g.add_argument("--toi", type=float, help="điểm đích Y cố định")
    ap.add_argument("--chu-ky", type=float, help="chu kỳ phách (giây); bỏ trống thì tự đo")
    ap.add_argument("--cua-so", type=float, default=3.0)
    a = ap.parse_args()
    x = np.frombuffer(subprocess.run(["ffmpeg", "-v", "error", "-i", a.nhac, "-vn", "-ac", "1", "-ar", str(SR), "-f", "f32le", "-"],
                                     capture_output=True, check=True).stdout, np.float32)
    fps = SR / HOP; w = np.hanning(N)
    S = np.array([np.abs(np.fft.rfft(x[s:s + N] * w)) for s in range(0, len(x) - N, HOP)])
    fl = np.maximum(0, np.diff(np.log1p(S * 10), axis=0)).sum(1); fl = (fl - fl.mean()) / fl.std()

    def seg(t0, dur):
        i = int(round(t0 * fps)); j = i + int(round(dur * fps))
        if i < 0 or j > len(fl): return None
        v = fl[i:j] - fl[i:j].mean(); return v / (np.linalg.norm(v) + 1e-9)

    W = a.cua_so
    def diem(X, Y):
        p = [seg(X - W, W), seg(Y - W, W), seg(X, W), seg(Y, W)]
        if any(v is None for v in p): return -1
        return float(min(np.dot(p[0], p[1]), np.dot(p[2], p[3])))

    res = []
    if a.toi is not None:
        for X in np.arange(a.tu, a.den, 0.005):
            res.append((diem(X, a.toi), X, a.toi))
    else:
        P = a.chu_ky
        if not P:
            v = fl[: int(120 * fps)] - fl[: int(120 * fps)].mean(); ac = np.correlate(v, v, "full")[len(v) - 1:]
            lag = np.arange(len(ac)) / fps; m = (lag > 0.33) & (lag < 1.0); P = lag[np.argmax(ac * m)]
        D0 = a.o_nhip * 4 * P
        for D in np.arange(D0 - 0.1, D0 + 0.1, 0.01):
            for X in np.arange(a.tu, a.den, 0.02):
                res.append((diem(X, X + D), X, X + D))
    res.sort(reverse=True)
    print("Điểm  X(nhảy từ)  Y(nhảy tới)  độ dài bỏ")
    shown = []
    for s, X, Y in res:
        if any(abs(X - q) < 0.3 for q in shown): continue
        shown.append(X); print(f"{s:5.3f}  {X:9.3f}  {Y:10.3f}  {Y - X:7.3f}")
        if len(shown) == 5: break


if __name__ == "__main__":
    main()
