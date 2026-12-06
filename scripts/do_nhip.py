#!/usr/bin/env python3
"""Đo nhịp bài nhạc: phách, ô nhịp (phách mạnh), đầu câu 8 ô nhịp.

Cách dùng (cần numpy; máy này có sẵn trong ~/.venvs/faster-whisper):
  PY=~/.venvs/faster-whisper/bin/python3
  $PY -I scripts/do_nhip.py nhac.m4a --moc 16.12,32.62,48.52 --ra du_an/nhip.json

  --moc   mốc lời hát đầu câu (giây, lấy từ faster-whisper word_timestamps), để
          xác định phách nào là phách mạnh. Không có thì đoán bằng tiếng trống trầm.
  --ra    ghi kết quả JSON: {"phach": [...], "o_nhip": [...], "dau_cau": [...], "chu_ky": 0.505}

In ra bảng ô nhịp (phút:giây) để chọn điểm cắt cảnh: cảnh mới phải VÀO HẲN đúng một ô nhịp
đầu câu hát (xem SKILL.md, mục "Cắt cảnh bám nhịp").
"""
import argparse, json, subprocess, sys

try:
    import numpy as np
except ImportError:
    sys.exit("Thiếu numpy. Chạy bằng: ~/.venvs/faster-whisper/bin/python3 -I scripts/do_nhip.py ...")

SR, HOP, N = 22050, 110, 2048


def doc_am(path):
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", path, "-vn", "-ac", "1", "-ar", str(SR), "-f", "f32le", "-"],
                         capture_output=True, check=True).stdout
    return np.frombuffer(raw, np.float32)


def onset(x):
    # tính theo từng khối để không tốn bộ nhớ với bài dài
    w = np.hanning(N).astype(np.float32); lo = np.fft.rfftfreq(N, 1 / SR) < 150
    fl, kk, prev = [], [], None
    starts = list(range(0, len(x) - N, HOP))
    for b in range(0, len(starts), 4000):
        L = np.log1p(np.abs(np.fft.rfft(np.stack([x[s:s + N] for s in starts[b:b + 4000]]) * w)).astype(np.float32) * 10)
        if prev is not None: L = np.vstack([prev, L])
        d = np.maximum(0, np.diff(L, axis=0)); prev = L[-1:]
        fl.append(d.sum(1)); kk.append(d[:, lo].sum(1))
    def chuan(v):
        v = v - np.convolve(v, np.ones(41) / 41, "same"); return np.maximum(v, 0)
    return chuan(np.concatenate(fl)), chuan(np.concatenate(kk))


def chu_ky(fl, fps):
    v = fl[: int(min(len(fl), 120 * fps))]; v = v - v.mean()
    ac = np.correlate(v, v, "full")[len(v) - 1:]
    lag = np.arange(len(ac)) / fps
    m = (lag > 0.33) & (lag < 1.0)
    return lag[np.argmax(ac * m)]


def bat_phach(fl, fps, P):
    on = fl / (fl.std() + 1e-9); n = len(on); P = P * fps
    D = np.zeros(n); bp = -np.ones(n, int)
    for t in range(n):
        hi = int(t - P / 2)
        if hi <= 0:
            D[t] = on[t]; continue
        prev = np.arange(max(int(t - 2 * P), 0), hi)
        sc = D[prev] - 100 * np.log((t - prev) / P) ** 2
        k = np.argmax(sc); D[t] = on[t] + sc[k]; bp[t] = prev[k]
    t = int(np.argmax(D[-int(2 * P):]) + n - int(2 * P)); out = []
    while t >= 0:
        out.append(t); t = bp[t]
    return np.array(out[::-1]) / fps


def mmss(t):
    return f"{int(t // 60)}:{t % 60:05.2f}"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("nhac"); ap.add_argument("--moc", default=""); ap.add_argument("--ra")
    a = ap.parse_args()
    x = doc_am(a.nhac); fps = SR / HOP
    fl, kick = onset(x)
    P = chu_ky(fl, fps)
    beats = bat_phach(fl, fps, P)
    moc = [float(v) for v in a.moc.split(",") if v.strip()]
    if moc:
        # phách mạnh: pha mod 4 mà các mốc đầu câu rơi vào nhiều nhất
        idx = [int(np.argmin(abs(beats - m))) for m in moc]
        pha = max(range(4), key=lambda k: sum(1 for i in idx if i % 4 == k))
        cach = "theo mốc lời"
    else:
        kv = np.array([kick[min(int(b * fps), len(kick) - 1)] for b in beats])
        pha = int(np.argmax([kv[k::4].mean() for k in range(4)])); cach = "theo trống trầm (nên đưa --moc cho chắc)"
    o = [float(beats[i]) for i in range(pha, len(beats), 4)]
    # đầu câu: ô nhịp gần mỗi mốc lời (nếu không có mốc: mỗi 8 ô nhịp tính từ ô đầu)
    dau = sorted({min(o, key=lambda b: abs(b - m)) for m in moc}) if moc else o[::8]
    ibi = np.diff(beats)
    print(f"Chu kỳ phách ≈ {np.median(ibi):.3f}s ({60 / np.median(ibi):.1f} BPM), ô nhịp ≈ {4 * np.median(ibi):.2f}s; phách mạnh {cach}.")
    print("Ô nhịp (phách mạnh):")
    print("  " + "  ".join(f"{mmss(t)}" for t in o))
    if dau:
        print("Đầu câu (theo mốc lời):", ", ".join(mmss(t) for t in dau))
    if a.ra:
        json.dump({"chu_ky": round(float(np.median(ibi)), 4), "phach": [round(float(b), 3) for b in beats],
                   "o_nhip": [round(t, 3) for t in o], "dau_cau": [round(t, 3) for t in dau]},
                  open(a.ra, "w"), ensure_ascii=False, indent=1)
        print("Đã ghi", a.ra)


if __name__ == "__main__":
    main()
