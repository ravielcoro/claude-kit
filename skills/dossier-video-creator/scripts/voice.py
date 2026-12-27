"""Acha a voz ja existente e gera a narracao por cena, com tempos reais de cada palavra."""
import difflib, glob, os, shutil, subprocess, urllib.request
from common import *

FABER = "https://github.com/OHF-Voice/voice-datasets/releases/download/v1.0.0/pt_BR-faber.zip"
GH = "https://github.com/k2-fsa/sherpa-onnx/releases/download/"
PIPER = GH + "tts-models/vits-piper-pt_BR-faber-medium.tar.bz2"  # voz de rascunho, segundos em vez de minutos
PARAKEET = GH + "asr-models/sherpa-onnx-nemo-parakeet-tdt-0.6b-v3-int8.tar.bz2"
CACHE = Path(os.environ.get("DOSSIER_CACHE", Path.home() / ".cache/dossier"))
AUD = (".wav", ".mp3", ".m4a", ".ogg", ".opus", ".flac")


def scan(case):
    """Ordem: escolha no .env, audio pronto, skill de narracao salva, rota compativel com OpenAI/OmniRoute, Faber."""
    env, found = load_env(case), []
    for base in [case, *case.parents][:4]:
        for f in sorted(glob.glob(str(base / "assets/voice_full.*")) + glob.glob(str(base / "assets/voice*.*"))):
            if f.lower().endswith(AUD) and Path(f).stem != "voice_track":
                found.append(dict(provider="file", voice=Path(f).name, path=f, where="assets"))
    roots = [case / ".claude/skills", *[p / ".claude/skills" for p in case.parents], Path.home() / ".claude/skills", SKILL.parent]
    for r in roots:
        for f in glob.glob(str(r / "**/narracao-*/SKILL.md"), recursive=True):
            if "faber" in Path(f).read_text("utf-8").lower():
                found.append(dict(provider="faber", voice="Faber (pt-BR)", where=f"skill {Path(f).parent.name}"))
    base = env.get("OMNIROUTE_BASE_URL") or env.get("TTS_BASE_URL")
    if base:
        found.append(dict(provider="openai_compat", voice=env.get("TTS_VOICE", "alloy"), where="rota de TTS no .env"))
    names = sorted(k for k in env if re.search(r"TTS|VOICE|ELEVEN|OMNIROUTE", k))
    found.append(dict(provider="faber", voice="Faber (pt-BR)", where="padrao da skill"))
    found.append(dict(provider="elenco", voice="Elenco", where="narrador poliglota e personagens"))
    found.append(dict(provider="rascunho", voice="Rascunho", where="voz rapida, so para ensaio"))
    uniq = []
    for f in found:
        if (f["provider"], f["voice"]) not in [(u["provider"], u["voice"]) for u in uniq]:
            uniq.append(f)
    want = env.get("DOSSIER_VOICE")
    sel = next((u for u in uniq if want and want.lower() in (u["provider"], u["voice"].lower())), uniq[0])
    d = dict(selected=sel, reason=f"DOSSIER_VOICE={want}" if want else "primeira da ordem de prioridade", found=uniq, env_names=names)
    wj(case / "assets/voice_selected.json", d)
    print("Voz:", sel["voice"], "|", sel["where"], "|", len(uniq), "opcao(oes)")
    return sel


def spoken(s):
    """Numeros por extenso. tts_text na cena vence."""
    if s.get("tts_text"):
        return s["tts_text"]
    from num2words import num2words
    t = re.sub(r"R\$\s?([\d.]+)", lambda m: num2words(int(m[1].replace(".", "")), lang="pt_BR") + " reais", s["voiceover_pt"])
    def hour(m):
        h = int(m[1])
        x = {1: "uma", 2: "duas", 21: "vinte e uma", 22: "vinte e duas"}.get(h) or num2words(h, lang="pt_BR")
        return x + (" hora" if h == 1 else " horas") + (" e " + num2words(int(m[2]), lang="pt_BR") if m[2] and int(m[2]) else "")
    t = re.sub(r"\b(\d{1,2})h(\d{2})?\b", hour, t)
    t = re.sub(r"(\d+)%", lambda m: num2words(int(m[1]), lang="pt_BR") + " por cento", t)
    t = re.sub(r"\b1º?(?= de (jan|fev|mar|abr|mai|jun|jul|ago|set|out|nov|dez))", "primeiro", t)
    return re.sub(r"\d{1,3}(?:\.\d{3})+|\d+", lambda m: num2words(int(m[0].replace(".", "")), lang="pt_BR").replace(",", ""), t)


def faber_ref():
    d = CACHE / "faber"
    if not (d / "ref.wav").exists():
        d.mkdir(parents=True, exist_ok=True)
        z = d / "faber.zip"
        urllib.request.urlretrieve(FABER, z)
        n = "pt-BR/0000000001_0300000050_General/0000000102"
        import zipfile
        with zipfile.ZipFile(z) as f:
            (d / "ref.txt").write_bytes(f.read(n + ".txt"))
            (d / "ref.webm").write_bytes(f.read(n + ".webm"))
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(d / "ref.webm"), "-ac", "1", "-ar", "24000", str(d / "ref.wav")], check=True)
        z.unlink()
    return str(d / "ref.wav"), (d / "ref.txt").read_text("utf-8").strip()


def fetch_model(url):
    """Baixa e abre o modelo uma vez so, no cache."""
    import tarfile
    d = CACHE / Path(url).name.removesuffix(".tar.bz2")
    if not d.exists():
        CACHE.mkdir(parents=True, exist_ok=True)
        z = CACHE / Path(url).name
        urllib.request.urlretrieve(url, z)
        with tarfile.open(z) as t:
            t.extractall(CACHE, filter="data")
        z.unlink()
    return d


def pcm(f):
    import numpy as np
    r = subprocess.run(["ffmpeg", "-v", "error", "-i", str(f), "-ac", "1", "-ar", "16000", "-f", "f32le", "-"], capture_output=True, check=True)
    return np.frombuffer(r.stdout, dtype=np.float32)


def synth(case, scenes, sel, force):
    out = case / "assets/voice"
    out.mkdir(parents=True, exist_ok=True)
    meta = rj(out / "meta.json", {})
    key = lambda s: f"{sel['provider']}|{sel['voice']}|{s.get('tts_seed', 7)}|{spoken(s)}"
    todo = [s for s in scenes if force or meta.get(s["id"]) != key(s) or not (out / f"{s['id']}.wav").exists()]
    if not todo:
        return print("Narracao: tudo pronto")
    if sel["provider"] == "elenco":  # tem conferencia palavra por palavra e cache proprio
        r = subprocess.run([str(CACHE / "venv-vox/bin/python"), str(SKILL / "scripts/elenco.py"), str(case)])
        return die("a narracao do elenco falhou") if r.returncode else None
    if sel["provider"] == "rascunho":
        import wave
        from piper import PiperVoice, SynthesisConfig
        pv = PiperVoice.load(str(next(fetch_model(PIPER).glob("*.onnx"))))
        def make(s, dst):
            with wave.open(dst, "wb") as f:
                pv.synthesize_wav(spoken(s), f, syn_config=SynthesisConfig(length_scale=1.08))
    elif sel["provider"] == "faber":
        import torch, soundfile as sf
        from qwen_tts import Qwen3TTSModel
        torch.set_num_threads(os.cpu_count() or 2)
        gpu = torch.cuda.is_available()
        local = CACHE / "qwen"  # modelo ja baixado, se houver
        m = Qwen3TTSModel.from_pretrained(str(local) if (local / "model.safetensors").exists() else "Qwen/Qwen3-TTS-12Hz-1.7B-Base", device_map="cuda:0" if gpu else "cpu", dtype=torch.bfloat16)
        ref, txt = faber_ref()
        def make(s, dst):
            torch.manual_seed(s.get("tts_seed", 7))
            w, sr = m.generate_voice_clone(text=spoken(s), language="Portuguese", ref_audio=ref, ref_text=txt,
                                           max_new_tokens=int(len(spoken(s).split()) / 2 * 12.5) + 60)
            sf.write(dst, w[0], sr)
    elif sel["provider"] == "openai_compat":
        env = load_env(case)
        base = (env.get("OMNIROUTE_BASE_URL") or env["TTS_BASE_URL"]).rstrip("/")
        tok = env.get("OMNIROUTE_API_KEY") or env.get("TTS_API_KEY", "")
        def make(s, dst):
            body = json.dumps(dict(model=env.get("TTS_MODEL", "tts-1"), voice=sel["voice"], input=spoken(s), response_format="wav")).encode()
            r = urllib.request.Request(base + "/audio/speech", body, {"Content-Type": "application/json", "Authorization": f"Bearer {tok}"})
            Path(dst).write_bytes(urllib.request.urlopen(r, timeout=180).read())
    else:
        die("provedor de voz desconhecido: " + sel["provider"])
    for s in todo:
        raw = out / f"{s['id']}.raw.wav"
        make(s, str(raw))
        # tira silencio das pontas; a pausa entre cenas entra na montagem
        trim = "silenceremove=start_periods=1:start_threshold=-45dB:start_silence=0.05"
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(raw), "-af", f"{trim},areverse,{trim},areverse,highpass=f=60,bass=g=3:f=130",
                        "-ar", "48000", "-ac", "1", str(out / f"{s['id']}.wav")], check=True)
        raw.unlink()
        meta[s["id"]] = key(s)
        wj(out / "meta.json", meta)
        print("voz", s["id"], flush=True)


def norm(w):
    import unicodedata
    return re.sub(r"[^a-z0-9]", "", unicodedata.normalize("NFD", w.lower()).encode("ascii", "ignore").decode())


def align(tokens, heard, t0, t1):
    """Encaixa os tempos ouvidos nas palavras do roteiro; interpola o que nao bateu."""
    a, b = [norm(t) for t in tokens], [norm(h[0]) for h in heard]
    st = [None] * len(a)
    for i, j, n in difflib.SequenceMatcher(None, a, b, autojunk=False).get_matching_blocks():
        for k in range(n):
            st[i + k] = heard[j + k][1]
    pts = [(-1, t0)] + [(i, v) for i, v in enumerate(st) if v is not None] + [(len(a), t1)]
    for (i, x), (j, y) in zip(pts, pts[1:]):
        for k in range(i + 1, j):
            st[k] = x + (y - x) * (k - i) / (j - i)
    return [round(float(v), 3) for v in st], round(difflib.SequenceMatcher(None, a, b, autojunk=False).ratio(), 3)


def likeness(text, heard):
    """Compara som com som: numero por extenso dos dois lados, letra por letra."""
    say = lambda x: norm("".join(spoken({"voiceover_pt": x}).split()))
    return round(difflib.SequenceMatcher(None, say(text), say(" ".join(h[0] for h in heard)), autojunk=False).ratio(), 3)


def transcribe(f):
    """Palavras com o tempo de cada uma. Whisper se ja houver o modelo; senao Parakeet, baixado do GitHub."""
    global _W
    if "_W" not in globals():
        try:
            from faster_whisper import WhisperModel
            _W = WhisperModel("small", compute_type="int8", local_files_only=True)
        except Exception:
            _W = None
    if _W is None:
        return parakeet(pcm(f))
    return [(w.word.strip(), w.start, w.end) for s in _W.transcribe(pcm(f), language="pt", word_timestamps=True)[0] for w in s.words]


def parakeet(x):
    import sherpa_onnx
    global _P
    if "_P" not in globals():
        d = fetch_model(PARAKEET)
        _P = sherpa_onnx.OfflineRecognizer.from_transducer(encoder=str(d / "encoder.int8.onnx"), decoder=str(d / "decoder.int8.onnx"), joiner=str(d / "joiner.int8.onnx"),
                                                          tokens=str(d / "tokens.txt"), model_type="nemo_transducer", num_threads=min(4, os.cpu_count() or 2))
    import numpy as np
    out, i, n = [], 0, len(x)
    while i < n:  # blocos de uns 25 s, cortados no ponto mais silencioso
        j = min(n, i + 25 * 16000)
        if j < n:
            a = j - 5 * 16000
            e = np.convolve(x[a:j] ** 2, np.ones(3200), "same")
            j = a + int(e.argmin())
        s = _P.create_stream()
        s.accept_waveform(16000, x[i:j])
        _P.decode_stream(s)
        for t, at in zip(s.result.tokens, s.result.timestamps):
            if t.startswith((" ", "\u2581")) or not out or out[-1][2] != i:
                out.append([t.strip(" \u2581"), at + i / 16000, i])
            else:
                out[-1][0] += t
        i = j
    return [(w, at, at + .2) for w, at, _ in out if norm(w)]


def test(case):
    """Gera so a primeira cena (ou avisa que o audio ja esta pronto)."""
    sel, s = scan(case), rj(case / "script/narration.json")["scenes"][0]
    if sel["provider"] == "file":
        return print("Audio pronto do usuario: nada a testar", sel["path"])
    synth(case, [s], sel, False)
    print("Ouca antes de gerar o resto:", case / f"assets/voice/{s['id']}.wav")


def run(case, force=False):
    nar = rj(case / "script/narration.json")
    sel = scan(case)
    sc, gap, t, rows = nar["scenes"], .28, 0.15, []
    if sel["provider"] == "file":
        dst = case / "assets/voice_track.wav"
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", sel["path"], "-af", "adelay=150,highpass=f=60", "-ar", "48000", "-ac", "1", str(dst)], check=True)
        heard, dur = transcribe(dst), len(pcm(dst)) / 16000
        toks = [(s["id"], w) for s in sc for w in s["voiceover_pt"].split()]
        st, _ = align([w for _, w in toks], heard, .15, dur)
        for n, s in enumerate(sc):
            mine = [k for k, x in enumerate(toks) if x[0] == s["id"]]
            rows.append(dict(id=s["id"], voice_start=st[mine[0]], words=[dict(t=toks[k][1], at=st[k]) for k in mine]))
        for r, s, nx in zip(rows, sc, rows[1:] + [None]):
            r["voice_end"] = nx["voice_start"] - .1 if nx else dur
            r["match"] = likeness(s["voiceover_pt"], [h for h in heard if r["voice_start"] - .15 <= h[1] < r["voice_end"] - .05])
    else:
        synth(case, sc, sel, force)
        for s in sc:
            f = case / f"assets/voice/{s['id']}.wav"
            dur = len(pcm(f)) / 16000
            toks = s["voiceover_pt"].split()
            heard = transcribe(f)
            st, _ = align(toks, heard, 0.02, dur)
            ratio = likeness(s.get("tts_text") or s["voiceover_pt"], heard)
            rows.append(dict(id=s["id"], voice_start=round(t, 3), voice_end=round(t + dur, 3), match=ratio,
                             words=[dict(t=w, at=round(t + x, 3)) for w, x in zip(toks, st)]))
            t += dur + gap + float(s.get("hold_s", 0))
    # corte entre cenas: 0.12 s antes da proxima fala, em quadro inteiro
    start = 0.0
    for n, (r, s) in enumerate(zip(rows, sc)):
        r["start"] = start
        end = rows[n + 1]["voice_start"] - .12 if n + 1 < len(rows) else r["voice_end"] + float(s.get("hold_s", 2.2))
        start = r["end"] = round(end * FPS) / FPS
        s["start_s"], s["end_s"] = round(r["start"], 2), round(r["end"], 2)
    if sel["provider"] != "file":
        inp, flt = [], []
        for n, r in enumerate(rows):
            inp += ["-i", str(case / f"assets/voice/{r['id']}.wav")]
            flt.append(f"[{n}]adelay={int(r['voice_start'] * 1000)}[a{n}]")
        mix = "".join(f"[a{n}]" for n in range(len(rows))) + f"amix=inputs={len(rows)}:normalize=0,apad=whole_dur={rows[-1]['end']}"
        subprocess.run(["ffmpeg", "-v", "error", "-y", *inp, "-filter_complex", ";".join(flt) + ";" + mix, "-ar", "48000", str(case / "assets/voice_track.wav")], check=True)
    wj(case / "script/timing.json", dict(total=rows[-1]["end"], scenes=rows))
    wj(case / "script/narration.json", nar)
    print(f"Duracao real: {rows[-1]['end']:.1f}s | alvo {nar.get('target_duration_s')}s")
    for r in rows:
        if r["match"] < .7:
            print(f"  ATENCAO {r['id']}: fala bate so {r['match']:.0%} com o roteiro; ouca ou mude tts_seed")
