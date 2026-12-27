"""Trilha original por codigo: suspense, tensao e drama, trocando de clima junto com os atos."""
import numpy as np
from scipy.signal import butter, sosfilt, fftconvolve

SR = 48000
BEAT = 60 / 72            # 72 bpm
BAR = 4 * BEAT
MOODS = ("suspense", "tensao", "drama", "silencio", "acao", "deboche")
# la menor, com a dominante no fim para pedir resolucao
CHORDS = dict(suspense=[(45, 52, 57, 60), (45, 52, 56, 60), (41, 53, 57, 60), (40, 52, 56, 59)],
              tensao=[(45, 57, 60, 64), (45, 57, 60, 65), (41, 57, 60, 65), (40, 56, 59, 64)],
              drama=[(45, 57, 60, 64), (41, 57, 60, 65), (48, 55, 60, 64), (43, 55, 59, 62), (45, 57, 60, 64), (41, 57, 60, 69), (38, 57, 62, 65), (40, 56, 59, 64)],
              acao=[(40, 52, 55, 59), (40, 52, 55, 59), (43, 55, 59, 62), (45, 57, 60, 64)],
              deboche=[(45, 57, 60, 64), (38, 57, 62, 65), (40, 56, 59, 64), (45, 57, 60, 64)])
MELODY = [(0, 76, 3), (3, 74, 1), (4, 72, 4), (8, 71, 1), (9, 72, 1), (10, 74, 2), (12, 71, 4), (16, 69, 2), (18, 72, 2), (20, 77, 4), (24, 74, 3), (27, 72, 1), (28, 71, 4)]
hz = lambda m: 440 * 2 ** ((m - 69) / 12)


def filt(x, f, kind="low"):
    return sosfilt(butter(2, f, kind, fs=SR, output="sos"), x)


def strings(m, dur, rng, cut=1800, att=.7, rel=1.2):
    """Naipe: cinco arcos levemente desafinados, vibrato e ataque lento."""
    t = np.arange(int((dur + rel) * SR)) / SR
    out = np.zeros((len(t), 2))
    for i in range(5):
        f = hz(m) * 2 ** (rng.uniform(-9, 9) / 1200)
        ph = f * t + .0035 * f / 5.3 * np.sin(2 * np.pi * rng.uniform(4.7, 5.7) * t + rng.uniform(0, 6)) * np.minimum(1, t / 1.2) + rng.uniform()
        x = sum(np.sin(2 * np.pi * h * ph) / h for h in range(1, min(14, int(9000 / f)) + 1))
        p = (i + .5) / 5
        out += x[:, None] * np.array([np.sqrt(1 - p), np.sqrt(p)])
    env = np.minimum(1, t / att) * np.clip((dur + rel - t) / rel, 0, 1)
    return np.stack([filt(out[:, k], cut) for k in (0, 1)], 1) * env[:, None] / 5


def piano(m, dur=4.5):
    t = np.arange(int(dur * SR)) / SR
    f = hz(m)
    x = sum(np.sin(2 * np.pi * f * h * (1 + .0004 * h * h) * t) * np.exp(-t * (.7 + h * .75)) / h ** 1.5 for h in range(1, 9) if f * h < 9000)
    return np.repeat((x * np.minimum(1, t / .004) * np.clip((dur - t) / .4, 0, 1))[:, None], 2, 1)


def pluck(m, dur=.5):
    t = np.arange(int(dur * SR)) / SR
    x = sum(np.sin(2 * np.pi * hz(m) * h * t) * np.exp(-t * (7 + 4 * h)) / h for h in range(1, 7))
    return np.repeat((x * np.minimum(1, t / .003))[:, None], 2, 1)


def heart():
    t = np.arange(int(.5 * SR)) / SR
    ph = 2 * np.pi * (56 * t + 3.2 * (1 - np.exp(-t * 30)))
    x = np.tanh(2.2 * np.sin(ph)) * np.exp(-t * 11)      # saturado: os harmonicos aparecem no celular
    return np.repeat(x[:, None], 2, 1)


def drum(kind, rng):
    t = np.arange(int(.35 * SR)) / SR
    if kind == "bumbo":
        x = np.tanh(2.5 * np.sin(2 * np.pi * (48 * t + 5 * (1 - np.exp(-t * 35))))) * np.exp(-t * 12)
    elif kind == "caixa":
        x = filt(rng.standard_normal(len(t)), 1400, "high") * np.exp(-t * 19) * .8 + np.sin(2 * np.pi * 190 * t) * np.exp(-t * 24)
    elif kind == "estalo":
        x = filt(rng.standard_normal(len(t)), 2200, "high") * np.exp(-t * 55)
    else:
        x = filt(rng.standard_normal(len(t)), 7500, "high") * np.exp(-t * 70)
    return np.repeat(x[:, None], 2, 1)


def bass(m, dur, drive=3.0):
    """Baixo com distorcao: os harmonicos fazem ele aparecer no alto-falante do celular."""
    t = np.arange(int(dur * SR)) / SR
    f = hz(m)
    x = np.tanh(drive * sum(np.sin(2 * np.pi * f * h * t) / h for h in range(1, 9)))
    return np.repeat((filt(x, 1700) * np.minimum(1, t / .004) * np.exp(-t * 2.5) * np.clip((dur - t) / .03, 0, 1))[:, None], 2, 1)


def layer(mood, total, seed=3):
    """Uma camada inteira do clima, do comeco ao fim; a montagem escolhe os trechos."""
    rng, n = np.random.default_rng(seed), int(total * SR)
    y = np.zeros((n + 8 * SR, 2))
    def put(x, at, g, pan=.5):
        i = int(at * SR)
        if i < n:
            x = x[:len(y) - i]
            y[i:i + len(x)] += x * g * np.array([np.sqrt(2 - 2 * pan), np.sqrt(2 * pan)])
    if mood == "silencio":
        return y[:n]
    ch = CHORDS[mood]
    for b in range(int(total / BAR) + 1):
        c, at = ch[b % len(ch)], b * BAR
        if mood == "suspense":
            put(strings(c[0] - 12, BAR, rng, 700, 1.2, 1.6), at, .26)
            put(strings(c[0], BAR, rng, 1100, 1.2, 1.6), at, .26)
            put(strings(c[1], BAR, rng, 900, 1.6, 1.6), at, .16)
            if b % 2:                                   # segunda menor bem aguda, quase inaudivel, da o desconforto
                put(strings(88, BAR, rng, 5000, 2, 2), at, .035, .3)
                put(strings(89, BAR, rng, 5000, 2.4, 2), at, .028, .7)
            for k, (d, m) in enumerate(((0, c[3] + 12), (1.5, c[2] + 12), (3, c[1] + 12))):
                if (b + k) % 3 != 2:
                    put(piano(m), at + d * BEAT, .22, .35 + .15 * k)
            for k in range(8):                          # relogio
                put(pluck(93 if k % 2 else 88, .12), at + k * BEAT / 2, .035, .75)
        if mood == "tensao":
            put(strings(c[0] - 12, BAR, rng, 900, .3, .6), at, .22)
            put(strings(c[0], BAR, rng, 1300, .3, .6), at, .2)
            for k in range(16):                         # ostinato de violoncelo
                put(strings((c[0], c[0], c[0] + 12, c[0], c[0] + 7, c[0], c[0] + 12, c[0] + 1)[k % 8], .07, rng, 1500, .012, .12), at + k * BEAT / 4, .34 if k % 4 == 0 else .2, .4)
            for k, m in enumerate(c[1:]):
                put(strings(m + 12, BAR, rng, 1500 + 500 * (b % 4), 1.4, .5), at, .06 + .025 * (b % 4), .25 + .25 * k)
            for d in (0, .38, 2, 2.38):
                put(heart(), at + d * BEAT, .42 if d in (0, 2) else .28)
        if mood == "acao":                              # 144 por minuto: riff em mi menor e bateria
            e = BEAT / 4
            for k, iv in enumerate((0, 0, 12, 0, 0, 10, 0, 7, 0, 0, 12, 0, 3, 5, 6, 7)):
                put(bass(c[0] - 12 + iv, e * .95), at + k * e, .42 if k % 4 == 0 else .3)
            for k in range(16):
                put(drum("prato", rng), at + k * e, .16 if k % 2 else .26, .65)
            for k in (0, 3, 4, 8, 11, 12):
                put(drum("bumbo", rng), at + k * e, .95)
            for k in (2, 6, 10, 14) + ((15,) if b % 4 == 3 else ()):
                put(drum("caixa", rng), at + k * e, .5)
            for m in c[1:] if b % 2 == 0 else ():
                put(strings(m + 12, .16, rng, 3500, .01, .15), at, .3)
        if mood == "deboche":                           # andar de quem apronta: pizzicato, baixo e estalo
            e = BEAT / 4
            for k, iv in ((0, 0), (4, 7), (8, 0), (10, 3), (12, 7), (14, 6)):
                put(bass(c[0] - 12 + iv, e * 1.6, 1.2), at + k * e, .34)
            for k, i in ((2, 1), (3, 2), (6, 3), (7, 2), (10, 1), (11, 3), (13, 2)):
                put(pluck(c[i] + 12, .4), at + k * e, .34, .35 + .1 * i)
            for k in (4, 12):
                put(drum("estalo", rng), at + k * e, .55, .6)
            for k in (0, 8):
                put(drum("bumbo", rng), at + k * e, .4)
        if mood == "drama":
            put(strings(c[0] - 12, BAR, rng, 600, .5, 1.4), at, .34)
            for k, m in enumerate(c[1:]):
                put(strings(m, BAR, rng, 1500, .8, 1.5), at, .15, .25 + .25 * k)
            for k, m in enumerate((c[0], c[1], c[2], c[3], c[2], c[3], c[2], c[1])):
                put(piano(m + (12 if k else 0), 3), at + k * BEAT / 2, .17 if k == 0 else .11, .4 + .03 * k)
    if mood == "drama":
        k = 0
        while k * 32 * BEAT < total:
            for b, m, d in MELODY:
                put(strings(m, d * BEAT, rng, 2600, .22, .5), (k * 32 + b) * BEAT, .2, .58)
            k += 1
    # sala grande: reverberacao de ruido com queda exponencial
    t = np.arange(int(2.6 * SR)) / SR
    wet = np.stack([fftconvolve(y[:, k], filt(rng.standard_normal(len(t)), 3800) * np.exp(-t * 2.4) * np.minimum(1, t / .02))[:len(y)] for k in (0, 1)], 1)
    y = y / (np.sqrt(np.mean(y[:n] ** 2)) + 1e-9)
    wet = wet / (np.sqrt(np.mean(wet[:n] ** 2)) + 1e-9)
    return filt((y + (.12 if mood in ("acao", "deboche") else .45) * wet)[:n].T, 48, "high").T


def compose(total, cues, files=None):
    """cues = [(inicio, clima)]. files = {clima: audio do usuario ja em 48 kHz estereo}. Troca de clima em 2 s."""
    n, files = int(total * SR), files or {}
    out, fade = np.zeros((n, 2)), 2.0
    t = np.arange(n) / SR
    joined = []
    for at, m in sorted(cues):
        if m not in MOODS:
            raise ValueError("clima desconhecido: " + m)
        if not joined or joined[-1][1] != m:
            joined.append((at, m))
    joined[0] = (0, joined[0][1])
    gain = dict(suspense=.9, tensao=1.12, drama=1.0, silencio=0, acao=1.05, deboche=.9)
    for i, (a, m) in enumerate(joined):
        b = joined[i + 1][0] if i + 1 < len(joined) else total
        i0, i1 = int(max(0, a - fade / 2) * SR), min(n, int((b + fade / 2) * SR))
        if m == "silencio":
            continue
        dur = (i1 - i0) / SR
        if m in files:
            x = files[m]
            x = np.tile(x, (int(np.ceil((i1 - i0) / len(x))), 1))[:i1 - i0]
            x = x / (np.sqrt(np.mean(x ** 2)) + 1e-9)
        else:
            x = layer(m, dur + .1, 3 + i)[:i1 - i0]
        s = t[i0:i0 + len(x)]
        up = np.ones(len(x)) if i == 0 else np.sin(np.pi / 2 * np.clip((s - a + fade / 2) / fade, 0, 1))
        dn = np.ones(len(x)) if b >= total else np.cos(np.pi / 2 * np.clip((s - b + fade / 2) / fade, 0, 1))
        out[i0:i0 + len(x)] += x * (up * dn * gain[m])[:, None]
    fi, fo = int(.6 * SR), int(min(3, total / 4) * SR)
    out[:fi] *= np.linspace(0, 1, fi)[:, None]
    out[-fo:] *= (np.linspace(1, 0, fo) ** 1.5)[:, None]
    out = np.tanh(out / 5) * 5
    return out / (np.abs(out).max() + 1e-9) * .8, joined
