#!/usr/bin/env python3
"""Corta uma leitura longa do dono em cenas: fatiar.py <caso> <audio limpo> <primeira cena> <ultima cena>. Grava <caso>/vozes/real."""
import subprocess, sys
from pathlib import Path
import numpy as np
from common import rj
import voice

case, src, ini, fim = Path(sys.argv[1]), sys.argv[2], sys.argv[3], sys.argv[4]
C = rj(case / "roteiro.json")["cenas"]
ids = [c["id"] for c in C]
C = C[ids.index(ini):ids.index(fim) + 1]
x = voice.pcm(src)
toks = [(c["id"], w) for c in C for w in c["fala"].split()]
at, igual = voice.align([w for _, w in toks], voice.parakeet(x), 0, len(x) / 16000)
print("Leitura bate com o roteiro:", f"{igual:.0%}")
e = np.convolve(x ** 2, np.ones(800) / 800, "same")
cortes = [0]
for k in range(1, len(toks)):
    if toks[k][0] != toks[k - 1][0]:  # corta no ponto mais quieto entre a ultima palavra e a proxima
        a, b = int(at[k - 1] * 16000) + 1600, int(at[k] * 16000) + 800
        cortes.append((a + int(e[a:b].argmin())) / 16000)
cortes.append(len(x) / 16000)
(case / "vozes/real").mkdir(parents=True, exist_ok=True)
t = "silenceremove=start_periods=1:start_threshold=-45dB:start_silence=0.05"
for c, a, b in zip(C, cortes, cortes[1:]):
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", str(a), "-t", str(b - a), "-i", src, "-af", f"{t},areverse,{t},areverse", "-ar", "48000", "-ac", "1", str(case / f"vozes/real/{c['id']}.wav")], check=True)
    print(c["id"], f"{a:.2f}-{b:.2f}s")
