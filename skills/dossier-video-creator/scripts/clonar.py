#!/usr/bin/env python3
"""Prepara uma gravacao para clonar a voz: clonar.py <caso> <audio> [quem]. Use so a propria voz ou voz autorizada.

Limpa, escolhe um trecho de 8 a 16 s que termina em pausa e anota o texto dele em <caso>/vozes (fora do git)."""
import subprocess, sys
from pathlib import Path
import numpy as np
import elenco, voice

case, src, quem = Path(sys.argv[1]), sys.argv[2], sys.argv[3] if len(sys.argv) > 3 else "narrador"
dst = case / "vozes"
dst.mkdir(parents=True, exist_ok=True)
cheio = dst / f"{quem}_inteiro.wav"
subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", src, "-vn", "-ac", "1", "-ar", "48000", "-af",
                "highpass=f=70,afftdn=nr=10:nf=-45,silenceremove=start_periods=1:start_threshold=-42dB:start_silence=0.05,loudnorm=I=-18:TP=-2,aresample=48000", str(cheio)], check=True)
x = voice.pcm(cheio)
e = np.sqrt(np.convolve(x ** 2, np.ones(3200) / 3200, "same"))[::1600]  # energia a cada 0,1 s
dur = len(x) / 16000
ruido, fala = 20 * np.log10(np.percentile(e, 5) + 1e-6), 20 * np.log10(np.percentile(e, 80) + 1e-6)
print(f"Gravacao: {dur:.1f}s | voz {fala - ruido:.0f} dB acima do ruido | {'boa' if dur >= 8 and fala - ruido > 18 else 'ruim: grave mais tempo ou em lugar mais quieto'}")
if dur < 5:
    sys.exit("Gravacao curta demais")
pausas = [0] + [i / 10 for i in range(2, len(e) - 2) if e[i] == e[i - 2:i + 3].min() and 20 * np.log10(e[i] + 1e-6) < ruido + 9] + [dur]
trechos = [(a, b) for a in pausas for b in pausas if 8 <= b - a <= 16] or [(0, min(dur, 16))]
vivo = lambda t: e[int(t[0] * 10):int(t[1] * 10)].std() / (e[int(t[0] * 10):int(t[1] * 10)].mean() + 1e-6)  # prefere o trecho com mais entonacao
a, b = max(trechos, key=vivo)
subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", str(a), "-t", str(b - a), "-i", str(cheio), str(dst / f"{quem}.wav")], check=True)
txt = elenco.ouve(dst / f"{quem}.wav").strip()
(dst / f"{quem}.txt").write_text(txt)
print(f"Trecho usado: {a:.1f}s a {b:.1f}s\nTexto: {txt}")
