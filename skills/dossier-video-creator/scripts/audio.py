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


def ambience(case, scenes, nar, total):
    """Trilha por clima. Musica do usuario: assets/trilha_suspense.mp3, trilha_tensao, trilha_drama."""
    import soundfile as sf
    import score
    files = {}
    for m in score.MOODS:
        f = next(iter(sorted((case / "assets").glob(f"trilha_{m}.*"))), None)
        if f:
            w = case / f"work/trilha_{m}.wav"
            w.parent.mkdir(exist_ok=True)
            subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(f), "-ar", str(SR), "-ac", "2", str(w)], check=True)
            files[m] = sf.read(str(w))[0]
    last = total * 2 / 3
    x, cues = score.compose(total, [(r["start"], nar[r["id"]].get("mood") or ("drama" if r["start"] > last else "suspense")) for r in scenes], files)
    print("Trilha:", " > ".join(f"{m} ({a:.0f}s)" for a, m in cues), "| sua musica: " + ", ".join(files) if files else "| original")
    return x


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
    aco = sum(np.sin(2 * np.pi * f * x(1.1)) * g for f, g in ((2310, 1), (3470, .8), (4890, .6), (6120, .5), (7350, .3))) * e(1.1, 6)
    espada = aco * .5
    espada[:int(.42 * SR)] += whoosh * 1.2  # corte no ar, tinido e carne
    espada[int(.16 * SR):int(.46 * SR)] += band(w(.3), 200, 1400) * e(.3, 14) * 1.3
    pop = np.sin(2 * np.pi * (520 * np.exp(-x(.5) * 22) + 60) * x(.5)) * e(.5, 12) + band(w(.5), 400, 3000) * e(.5, 11) * .7
    choque = np.sign(np.sin(2 * np.pi * 58 * x(.9))) * band(w(.9), 1200, 8000) * (.5 + .5 * np.sin(x(.9) * 71) ** 2) * e(.9, 2.5)
    explosao = np.sin(2 * np.pi * (58 - 16 * x(2.2)) * x(2.2)) * e(2.2, 2) + band(w(2.2), 60, 900) * e(2.2, 3) * 1.3
    soco = np.sin(2 * np.pi * (130 * np.exp(-x(.35) * 9) + 45) * x(.35)) * e(.35, 11) + band(w(.35), 300, 2400) * e(.35, 40)
    return {k: v / np.abs(v).max() * .9 for k, v in dict(espada=espada, pop=pop, choque=choque, explosao=explosao, soco=soco, whoosh=whoosh, stamp=stamp, key=key, paper=paper, riser=riser, boom=boom).items()}


def run(case):
    tm = rj(case / "script/timing.json") or die("rode a voz antes")
    nar = {s["id"]: s for s in rj(case / "script/narration.json")["scenes"]}
    total = tm["total"]
    shots = {s["id"]: s["shots"] for s in (rj(case / "work/props.json") or {"scenes": []})["scenes"]}
    late = {s["id"]: s.get("delay", 0) / FPS for s in (rj(case / "work/props.json") or {"scenes": []})["scenes"]}
    own = next((f for f in sorted((case / "assets").glob("ambience.*")) if f.stem == "ambience" and f.name != "ambience.wav"), None)
    if own:
        print("Trilha: usando", own.name)
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-stream_loop", "-1", "-i", str(own), "-t", str(total), "-ar", str(SR), "-ac", "2",
                        "-af", f"afade=t=out:st={total - 1.8}:d=1.8", str(case / "assets/ambience.wav")], check=True)
    else:
        wav(case / "assets/ambience.wav", ambience(case, tm["scenes"], nar, total))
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
            name, at, g = dict(corte=("whoosh", -.12, .3), impacto=("boom", .05, .45), papel=("paper", .1, .3), tecla=("key", .1, .25), tensao=("riser", 0, .2), carimbo=("stamp", float(s.get("overlay_at", .9)), .6))[k]
            put(name, r["start"] + at, g)
        for x in shots.get(r["id"], []):
            at = r["start"] + x["from"] / FPS
            if x.get("som"):
                put(x["som"], at, .5)
            if x["enter"] == "whip":
                put("whoosh", at - .12, .3)
            if x["enter"] == "flash" and not x.get("som"):
                put("boom", at, .2)
            if x["layout"] in ("polaroid", "print"):
                put("paper", at + .05, .3)
        if s["on_screen_title"] and st not in ("stamp", "none"):
            for k in range(min(len(s["on_screen_title"]), 26)):
                put("key", r["start"] + .2 + late.get(r["id"], 0) + k * .045, .10 + .04 * (k % 3))
    if len(tm["scenes"]) > 1 and tm["scenes"][0]["end"] > 2:
        put("riser", tm["scenes"][0]["end"] - 1.6, .22)
    wav(case / "assets/sfx_track.wav", bus[:int(total * SR)])
    a = case / "assets"
    # a voz empurra a trilha para baixo (ducking); os efeitos descem menos
    alvo = rj(case / "script/narration.json").get("trilha_lufs", -21)
    flt = ("[0]loudnorm=I=-16:TP=-2:LRA=7,aresample=48000,asplit=3[v][k1][k2];"
           f"[1]loudnorm=I={alvo}:TP=-4,aresample=48000[am];[2]aformat=channel_layouts=stereo[fx];"
           "[k1]aformat=channel_layouts=stereo[k1s];[k2]aformat=channel_layouts=stereo[k2s];"
           "[am][k1s]sidechaincompress=threshold=0.03:ratio=3:attack=25:release=450[amd];"
           "[fx][k2s]sidechaincompress=threshold=0.05:ratio=2.5:attack=8:release=200[fxd];"
           "[amd]asplit[amx][amo];[v]aformat=channel_layouts=stereo[vs];"
           "[vs][amx][fxd]amix=inputs=3:normalize=0:duration=longest,loudnorm=I=-14:TP=-1.5:LRA=9,aresample=48000[mix]")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(a / "voice_track.wav"), "-i", str(a / "ambience.wav"), "-i", str(a / "sfx_track.wav"),
                    "-filter_complex", flt, "-map", "[mix]", "-t", str(total), str(a / "mix.wav"), "-map", "[amo]", "-t", str(total), str(a / "ambience_ducked.wav")], check=True)
    print("Audio pronto: assets/mix.wav")
