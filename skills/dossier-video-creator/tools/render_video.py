#!/usr/bin/env python3
"""Previa rapida em 720p ou render final em 1080x1920.

  render_video.py preview --case assets/<caso> [--inicio 0] [--duracao 20]
  render_video.py final   --case assets/<caso> [--teste]
"""
import argparse, subprocess, sys, time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "scripts"))
from common import *
import qa, review, video


def preview(case, start, length):
    video.build(case)
    mix = case / "assets/mix.wav"
    if not mix.exists():
        die("falta o som: rode a voz antes")
    total = rj(case / "work/props.json")["total"]
    a, b = round(start * FPS), min(round((start + length) * FPS), total) - 1
    if a >= total:
        die(f"o video tem {total / FPS:.0f}s")
    tmp, out, t = case / "work/previa_muda.mp4", case / "out/previa_720p.mp4", time.time()
    video.node(case, "--range", a, b, tmp)
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(tmp), "-ss", str(a / FPS), "-i", str(mix), "-map", "0:v", "-map", "1:a", "-c:v", "copy", "-c:a", "aac", "-shortest", "-movflags", "+faststart", str(out)], check=True)
    tmp.unlink()
    print(f"Previa de {(b - a + 1) / FPS:.0f}s em {time.time() - t:.0f}s: {out}")


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("cmd", choices=["preview", "final"])
    p.add_argument("--case", required=True)
    p.add_argument("--inicio", type=float, default=0)
    p.add_argument("--duracao", type=float, default=20)
    p.add_argument("--teste", action="store_true", help="aceita voz de rascunho")
    a = p.parse_args()
    c = Path(a.case).resolve()
    if a.cmd == "preview":
        preview(c, a.inicio, a.duracao)
    else:
        video.build(c)
        review.render_gate(c, a.teste)
        video.render(c)
        sys.exit(0 if qa.run(c) else 2)
