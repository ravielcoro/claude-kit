#!/usr/bin/env python3
"""Narrador poliglota com elenco (VoxCPM2, Apache-2.0). Cada personagem tem a sua voz e cada fala e conferida palavra por palavra.

  elenco.py <pasta do caso> [cena ...]     le roteiro.json e grava assets/voice/<cena>.wav
  clonar.py <pasta do caso> <audio>        usa a voz do dono (so a propria ou com autorizacao) como narrador

Na fala, [personagem: texto] troca de voz, [personagem/tom: texto] troca tambem o tom e <tom> muda o tom do narrador. As vozes ficam em vozes/ e foram criadas por descricao: nao imitam ninguem.
Roda no ambiente ~/.cache/dossier/venv-vox, com o modelo em ~/.cache/dossier/voxcpm2 e o Whisper em ~/.cache/dossier/whisper."""
import torch
if not hasattr(torch.jit, "script"):  # torch novo tirou o script; o modelo so usa como enfeite
    _s = lambda f=None, *a, **k: f if f is not None else (lambda g: g)
    for n in ("script", "ignore", "export", "unused"):
        if not hasattr(torch.jit, n):
            setattr(torch.jit, n, _s)
import difflib, hashlib, json, os, re, subprocess, sys, unicodedata
from pathlib import Path
import numpy as np, soundfile as sf

CACHE, AQUI = Path.home() / ".cache/dossier", Path(__file__).resolve().parent.parent / "vozes"
MINHAS = Path("/nao-existe")  # <caso>/vozes: voz clonada do dono, fica fora do git e vence a de fabrica
# tom: (instrucao para o modelo, volume final). Em ingles onde o efeito medido foi mais forte
TOM = {"susp": ("whispering very softly, suspenseful, breathy", -21), "grito": ("shouting, extremely excited, loud and high energy", -15),
       "riso": ("rindo enquanto fala, achando muita graça)[laughing](", -17), "anima": ("muito empolgado, animado e rápido", -17),
       "deboche": ("debochado e irônico, com um sorriso na voz", -18), "serio": ("sério e grave, um pouco mais devagar", -18),
       "susto": ("assustado, espantado, voz aguda", -16), "curioso": ("curioso e intrigado, tom de quem conta uma fofoca", -18),
       "triste": ("triste, com pena, voz caída", -19), "choro": ("crying, sobbing, whiny sad voice", -17),
       "deadpool": ("travesso, elétrico, voz mais aguda, segurando a risada", -16), "vigia": ("solemn, very deep voice, slow and majestic", -17),
       "vilao": ("furious tiny villain, screaming orders in a shrill high voice", -15), "vermelha": ("sinister, calm, slow, low whispery voice", -19),
       "wolverine": ("rouco, mal-humorado, falando entre os dentes", -17)}
CLIMA = {"acao": "anima", "deboche": "deboche", "drama": "triste", "suspense": "susp", "silencio": "deboche", "tensao": "serio"}
FILTRO = {"vigia": "asetrate=48000*0.86,aresample=48000,atempo=1.1,aecho=0.8:0.6:70:0.25", "vermelha": "aecho=0.8:0.7:45|90:0.3|0.18",
          "wolverine": "asetrate=48000*0.92,aresample=48000,atempo=1.05"}
PRONUNCIA = {}
_m = _w = None


def partes(fala, clima="acao"):
    """[(quem, tom, texto)] a partir de '<susp> narra [deadpool: fala] <riso> narra'."""
    out, tom = [], CLIMA.get(clima, "deboche")
    for q, t, a, n, b in re.findall(r"\[(\w+)(?:/(\w+))?: ([^\]]+)\]|<(\w+)>|([^\[\]<>]+)", fala):
        if n:
            tom = n
        elif (a or b).strip():
            out.append((q, t or (q if q in TOM else "deboche"), a.strip()) if q else ("narrador", tom, b.strip()))
    return out


def voz(t):
    """Grafia so para a voz, para palavra que o modelo erra."""
    for a, b in PRONUNCIA.items():
        t = re.sub(rf"\b{a}\b", b, t)
    return t


def modelo():
    global _m
    if _m is None:
        from voxcpm import VoxCPM
        torch.set_num_threads(os.cpu_count() or 2)
        _m = VoxCPM.from_pretrained(str(CACHE / "voxcpm2"), load_denoiser=False, optimize=False)
    return _m


def ouve(f):
    global _w
    import sherpa_onnx, voice
    if _w is None:
        d = str(CACHE / "whisper/turbo-")
        _w = sherpa_onnx.OfflineRecognizer.from_whisper(encoder=d + "encoder.int8.onnx", decoder=d + "decoder.int8.onnx", tokens=d + "tokens.txt", language="pt", task="transcribe", num_threads=os.cpu_count() or 2)
    s = _w.create_stream()
    x = voice.pcm(f)  # silencio nas pontas: sem ele o Whisper inventa ou corta palavra em fala curta
    s.accept_waveform(16000, np.concatenate([np.zeros(12800, np.float32), x, np.zeros(19200, np.float32)]))
    _w.decode_stream(s)
    return s.result.text


IGUAIS = {"pra": "para", "pro": "para o", "tá": "está", "tava": "estava", "tô": "estou", "dr": "doutor", "1": "um", "porque": "por que", "ok": "okay", "né": "não é"}


def erros(texto, ouvido):
    n = lambda s: " ".join(IGUAIS.get(w, w) for w in re.findall(r"\w+", unicodedata.normalize("NFC", s.lower())) if not re.fullmatch(r"(h?[aeiu]h?){2,}|k+|a+h+|o+h+", w)).split()  # risada nao e erro
    a, b = n(texto), n(ouvido)
    return [(" ".join(a[i:j]), " ".join(b[k:l])) for o, i, j, k, l in difflib.SequenceMatcher(None, a, b, autojunk=False).get_opcodes() if o != "equal"]


def referencia(quem, narrador="narrador"):
    """Voz do dono para o personagem; senao a voz do dono mudando o tom; senao a de fabrica."""
    for f in (MINHAS / f"{quem}.wav", MINHAS / "narrador.wav"):
        if f.exists():
            return f
    return AQUI / f"{narrador if quem == 'narrador' else quem}.wav"


def fala(quem, texto, tom, dst, semente=1, tentativas=4, narrador="narrador"):
    """Grava ate sair sem erro; fica com a melhor tentativa."""
    ref = referencia(quem, narrador)
    est, alvo = TOM[tom]
    pre = f"({est})" if not est.endswith("(") else f"({est[:-1]}"
    best = None
    for k in range(tentativas):
        torch.manual_seed(semente * 100 + k)
        w = modelo().generate(text=pre + voz(texto), reference_wav_path=str(ref), cfg_value=2.0, inference_timesteps=10)
        tmp = dst.with_suffix(".tmp.wav")
        sf.write(tmp, w, modelo().tts_model.sample_rate)
        corta = "silenceremove=start_periods=1:start_threshold=-45dB:start_silence=0.03"
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(tmp), "-af", ",".join(filter(None, [f"aresample=48000,{corta},areverse,{corta},areverse", FILTRO.get(quem), f"loudnorm=I={alvo}:TP=-1.5:LRA=9,aresample=48000"])),
                        "-ar", "48000", "-ac", "1", str(dst)], check=True)
        tmp.unlink()
        ritmo = len(texto.split()) / (sf.info(dst).duration + .01)
        e = erros(texto, ouve(dst))
        nota = sum(max(len(a.split()), len(b.split())) for a, b in e) + (0 if 1.2 < ritmo < 5 else 2)
        if best is None or nota < best[0]:
            best = (nota, e, dst.read_bytes(), k)
        if nota == 0:
            break
    dst.write_bytes(best[2])
    return best[1], best[3]


def cena(case, c, narrador="narrador"):
    real = case / f"vozes/real/{c['id']}.wav"  # cena que o dono gravou de verdade
    if real.exists():
        (case / "assets/voice").mkdir(parents=True, exist_ok=True)
        (case / f"assets/voice/{c['id']}.wav").write_bytes(real.read_bytes())
        return []
    tmp = case / "work/partes"
    tmp.mkdir(parents=True, exist_ok=True)
    peda, ruim = [], []
    for quem, tom, texto in partes(c.get("fala_voz") or c["fala"], c.get("clima")):
        minha = referencia(quem)
        h = hashlib.sha256((minha.read_bytes() if minha.parent == MINHAS else b"") + json.dumps(["v3", quem, tom, voz(texto), c.get("semente", 1), narrador, FILTRO.get(quem), TOM[tom]]).encode()).hexdigest()[:12]
        f, j = tmp / f"{h}.wav", tmp / f"{h}.json"
        if not j.exists():
            e, k = fala(quem, texto, tom, f, c.get("semente", 1), narrador=narrador)
            j.write_text(json.dumps(e, ensure_ascii=False))
            print(f"  {c['id']} {quem}/{tom}: {'ok' if not e else e} (tentativa {k + 1})", flush=True)
        ruim += json.loads(j.read_text())
        x, sr = sf.read(f)
        if peda:
            peda.append(np.zeros(int(.16 * sr)))
        peda.append(x)
    dst = case / f"assets/voice/{c['id']}.wav"
    dst.parent.mkdir(parents=True, exist_ok=True)
    sf.write(dst, np.concatenate(peda), 48000)
    return ruim


if __name__ == "__main__":
    case = Path(sys.argv[1])
    MINHAS = case / "vozes"
    d = json.loads((case / "roteiro.json").read_text())
    PRONUNCIA.update(d.get("pronuncia", {}))
    ruins = {}
    for c in d["cenas"]:
        if len(sys.argv) < 3 or c["id"] in sys.argv[2:]:
            r = cena(case, c, d.get("narrador", "narrador"))
            print("voz", c["id"], flush=True)
            if r:
                ruins[c["id"]] = r
    print("Palavras a conferir:", ruins or "nenhuma")
