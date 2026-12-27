"""Trilha ambiente e efeitos feitos por codigo (sem direito autoral de terceiros) + mixagem com ducking."""
import subprocess
import numpy as np
from common import *

SR = 48000


def wav(p, x):
    import soundfile as sf
    Path(p).parent.mkdir(parents=True, exist_ok=True)
    sf.write(str(p), np.clip(x, -1, 1).astype(np.float32), SR, subtype="PCM_16")


def band(x, lo, hi):
    from scipy.signal import butter, sosfilt
    return sosfilt(butter(2, [lo, hi], "bandpass", fs=SR, output="sos"), x)


def ambience(total, seed=11):
    rng, n = np.random.default_rng(seed), int(total * SR)
    t = np.arange(n) / SR
    L, R = np.zeros(n), np.zeros(n)
    for f, a in ((55, .30), (82.4, .20), (110, .16), (164.8, .09), (220, .06), (233.1, .025)):
        lfo = .7 + .3 * np.sin(2 * np.pi * t * rng.uniform(.03, .09) + rng.uniform(0, 6))
        L += a * lfo * np.sin(2 * np.pi * f * .9985 * t)
        R += a * lfo * np.sin(2 * np.pi * f * 1.0015 * t + .5)
    wind = band(rng.standard_normal(n), 180, 900) * (.5 + .5 * np.sin(2 * np.pi * t * .05)) * .10
    L, R = L * .45 + wind, R * .45 + np.roll(wind, 900)
    # notas esparsas de piano, em la menor
    def note(f, d=5.0):
        x = np.arange(int(d * SR)) / SR
        return sum(np.sin(2 * np.pi * f * h * x) * np.exp(-x * (1.0 + h * .7)) / h ** 1.6 for h in range(1, 7)) * np.minimum(1, x / .006)
    seq, k, at = [220, 329.6, 261.6, 246.9, 220, 207.7], 0, 1.2
    while at < total - 1:
        x = note(seq[k % 6]) * .16
        for delay, g in ((0, 1), (.31, .35), (.67, .18)):
            i = int((at + delay) * SR)
            m = min(len(x), n - i)
            if m > 0:
                L[i:i + m] += x[:m] * g * (.9 if delay == 0 else .5)
                R[i:i + m] += x[:m] * g * (.7 if delay == 0 else 1)
        at += 3.4 if k % 3 else 4.6
        k += 1
    y = np.stack([L, R], 1)
    fi, fo = int(.8 * SR), int(1.8 * SR)
    y[:fi] *= np.linspace(0, 1, fi)[:, None]
    y[-fo:] *= np.linspace(1, 0, fo)[:, None]
    return y / np.abs(y).max() * .7


def sfx():
    rng = np.random.default_rng(5)
    e = lambda d, k: np.exp(-np.arange(int(d * SR)) / SR * k)
    x = lambda d: np.arange(int(d * SR)) / SR
    w = lambda d: rng.standard_normal(int(d * SR))
    whoosh = band(w(.42), 300, 2600) * np.sin(np.pi * x(.42) / .42) ** 2
    stamp = np.sin(2 * np.pi * (95 - 60 * x(.4)) * x(.4)) * e(.4, 13) + band(w(.4), 700, 3500) * e(.4, 60) * .7
    key = band(w(.05), 1800, 6000) * e(.05, 130) + np.sin(2 * np.pi * 420 * x(.05)) * e(.05, 120) * .3
    paper = band(w(.35), 1500, 7000) * np.abs(np.sin(x(.35) * 40)) * np.sin(np.pi * x(.35) / .35)
    riser = band(w(1.6), 250, 1800) * (x(1.6) / 1.6) ** 3
    boom = np.sin(2 * np.pi * (70 - 14 * x(1.6)) * x(1.6)) * e(1.6, 3) + band(w(1.6), 90, 420) * e(1.6, 7) * .5
    return {k: v / np.abs(v).max() * .9 for k, v in dict(whoosh=whoosh, stamp=stamp, key=key, paper=paper, riser=riser, boom=boom).items()}


def run(case):
    tm = rj(case / "script/timing.json") or die("rode a voz antes")
    nar = {s["id"]: s for s in rj(case / "script/narration.json")["scenes"]}
    total = tm["total"]
    shots = {s["id"]: s["shots"] for s in (rj(case / "work/props.json") or {"scenes": []})["scenes"]}
    own = next((f for f in sorted((case / "assets").glob("ambience.*")) if f.stem == "ambience" and f.name != "ambience.wav"), None)
    if own:
        print("Trilha: usando", own.name)
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-stream_loop", "-1", "-i", str(own), "-t", str(total), "-ar", str(SR), "-ac", "2",
                        "-af", f"afade=t=out:st={total - 1.8}:d=1.8", str(case / "assets/ambience.wav")], check=True)
    else:
        wav(case / "assets/ambience.wav", ambience(total))
    fx = sfx()
    for k, v in fx.items():
        wav(case / f"assets/sfx/{k}.wav", v)
    bus = np.zeros(int(total * SR) + SR)
    def put(name, at, g):
        i = max(0, int(at * SR))
        x = fx[name][:max(0, len(bus) - i)]
        bus[i:i + len(x)] += x * g
    for n, r in enumerate(tm["scenes"]):
        s = nar[r["id"]]
        st = s["overlay_style"]
        if n:
            put("whoosh", r["start"] - .2, .16)
        if st in ("hook", "title_card", "cta"):
            put("boom", r["start"] + .05, .5)
        if st == "stamp":
            put("stamp", r["start"] + float(s.get("overlay_at", .9)), .55)
        if st in ("document", "quote"):
            put("paper", r["start"] + .15, .22)
        if st == "name_card":
            put("key", r["start"] + .1, .2)
        for k in aslist(s.get("sfx")):
            name, at, g = dict(corte=("whoosh", -.12, .3), impacto=("boom", .05, .45), papel=("paper", .1, .3), tecla=("key", .1, .25), tensao=("riser", 0, .2))[k]
            put(name, r["start"] + at, g)
        for x in shots.get(r["id"], []):
            at = r["start"] + x["from"] / FPS
            if x["enter"] == "whip":
                put("whoosh", at - .12, .3)
            if x["enter"] == "flash":
                put("boom", at, .2)
            if x["layout"] in ("polaroid", "print"):
                put("paper", at + .05, .3)
        if s["on_screen_title"] and st not in ("stamp", "none"):
            for k in range(min(len(s["on_screen_title"]), 26)):
                put("key", r["start"] + .2 + k * .045, .10 + .04 * (k % 3))
    if len(tm["scenes"]) > 1 and tm["scenes"][0]["end"] > 2:
        put("riser", tm["scenes"][0]["end"] - 1.6, .22)
    wav(case / "assets/sfx_track.wav", bus[:int(total * SR)])
    a = case / "assets"
    # a voz empurra a trilha para baixo (ducking); os efeitos descem menos
    flt = ("[0]loudnorm=I=-16:TP=-2:LRA=7,aresample=48000,asplit=3[v][k1][k2];"
           "[1]loudnorm=I=-24:TP=-5,aresample=48000[am];[2]aformat=channel_layouts=stereo[fx];"
           "[k1]aformat=channel_layouts=stereo[k1s];[k2]aformat=channel_layouts=stereo[k2s];"
           "[am][k1s]sidechaincompress=threshold=0.03:ratio=3:attack=25:release=450[amd];"
           "[fx][k2s]sidechaincompress=threshold=0.05:ratio=2.5:attack=8:release=200[fxd];"
           "[amd]asplit[amx][amo];[v]aformat=channel_layouts=stereo[vs];"
           "[vs][amx][fxd]amix=inputs=3:normalize=0:duration=longest,loudnorm=I=-14:TP=-1.5:LRA=9,aresample=48000[mix]")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(a / "voice_track.wav"), "-i", str(a / "ambience.wav"), "-i", str(a / "sfx_track.wav"),
                    "-filter_complex", flt, "-map", "[mix]", "-t", str(total), str(a / "mix.wav"), "-map", "[amo]", "-t", str(total), str(a / "ambience_ducked.wav")], check=True)
    print("Audio pronto: assets/mix.wav")
