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
# tom -> volume final. A emocao vem de um trecho real do narrador naquele tom (vozes/tons/<tom>.wav + .txt), nao de instrucao: soa natural e nao muda a pessoa
TOM = {"base": -18, "deboche": -18, "anima": -17, "grito": -16, "serio": -18.5}
CLIMA = {"acao": "anima", "deboche": "deboche", "suspense": "serio", "tensao": "serio", "drama": "serio"}
PERSONAGEM = {"deadpool": "deadpool", "vigia": "serio", "vilao": "grito", "vermelha": "serio", "wolverine": "serio"}  # tom de partida de cada um
FILTRO = {"vigia": "asetrate=48000*0.86,aresample=48000,atempo=1.1,aecho=0.8:0.6:70:0.25", "vermelha": "aecho=0.8:0.7:45|90:0.3|0.18",
          "wolverine": "asetrate=48000*0.92,aresample=48000,atempo=1.05", "vilao": "asetrate=48000*1.18,aresample=48000,atempo=0.9"}
PRONUNCIA = {}
_m = _w = None


def partes(fala, clima="acao"):
    """[(quem, tom, texto)] a partir de '<susp> narra [deadpool: fala] <riso> narra'."""
    out, tom = [], CLIMA.get(clima, "base")
    for q, t, a, n, b in re.findall(r"\[(\w+)(?:/(\w+))?: ([^\]]+)\]|<(\w+)>|([^\[\]<>]+)", fala):
        if n:
            tom = n
        elif (a or b).strip():
            out.append((q, t or PERSONAGEM.get(q, "base"), a.strip()) if q else ("narrador", tom, b.strip()))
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


IGUAIS = {"pra": "para", "pro": "para o", "tá": "está", "tava": "estava", "tô": "estou", "dr": "doutor", "1": "um", "2": "dois", "3": "três", "su": "sue", "porque": "por que", "ok": "okay", "né": "não é"}


def erros(texto, ouvido):
    n = lambda s: " ".join(IGUAIS.get(w, w) for w in re.findall(r"\w+", unicodedata.normalize("NFC", s.lower())) if not re.fullmatch(r"(h?[aeiu]h?){2,}|k+|a+h+|o+h+", w)).split()  # risada nao e erro
    a, b = n(texto), n(ouvido)
    return [(" ".join(a[i:j]), " ".join(b[k:l])) for o, i, j, k, l in difflib.SequenceMatcher(None, a, b, autojunk=False).get_opcodes() if o != "equal"]


def referencia(quem, tom, narrador="narrador"):
    """Trecho que ensina a voz: o personagem gravado pelo dono, o tom gravado pelo dono, a voz dele, ou a de fabrica."""
    for f in (MINHAS / f"{quem}.wav" if quem != "narrador" else None, MINHAS / f"tons/{tom}.wav", MINHAS / "narrador.wav"):
        if f and f.exists():
            return f
    return AQUI / f"{narrador if quem == 'narrador' else quem}.wav"


def fala(quem, texto, tom, dst, semente=1, tentativas=4, narrador="narrador"):
    """Grava ate sair com as palavras certas e a cara do narrador; fica com a melhor tentativa. Devolve as medidas."""
    import medidor
    ref, alvo = referencia(quem, tom, narrador), TOM.get(tom, -17)
    dono = sorted([*MINHAS.glob("tons/*.wav"), *MINHAS.glob("narrador.wav")]) or [ref]
    txt = ref.with_suffix(".txt")
    # o modelo cola os dois textos: sem o espaco, "sofa.E o" sai falado "sofa ponto E o"
    kw = dict(prompt_wav_path=str(ref), prompt_text=txt.read_text("utf-8").strip() + " ") if txt.exists() else {}
    best = None
    for k in range(tentativas):
        torch.manual_seed(semente * 100 + k)
        w = modelo().generate(text=voz(texto), reference_wav_path=str(ref), cfg_value=2.0, inference_timesteps=10, **kw)
        tmp = dst.with_suffix(".tmp.wav")
        sf.write(tmp, w, modelo().tts_model.sample_rate)
        corta = "silenceremove=start_periods=1:start_threshold=-45dB:start_silence=0.03"
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(tmp), "-af", ",".join(filter(None, [f"aresample=48000,{corta},areverse,{corta},areverse", FILTRO.get(quem), f"loudnorm=I={alvo}:TP=-1.5:LRA=9,aresample=48000"])),
                        "-ar", "48000", "-ac", "1", str(dst)], check=True)
        ritmo = len(texto.split()) / (sf.info(dst).duration + .01)
        e = erros(texto, ouve(dst))
        med = medidor.compara(dono, tmp)  # antes do filtro de personagem
        tmp.unlink()
        piso = med["piso"] - (0 if quem == "narrador" else .1)
        st = med["semitons"] or 0
        nota = max(0, piso - med["semelhanca"]) * 12 + max(0, st - 9, -4 - st) * .4 + sum(max(len(a.split()), len(b.split())) for a, b in e) + (0 if 1.2 < ritmo < 5 else 2)
        if best is None or nota < best[0]:
            best = (nota, dict(med, erros=e, nota=round(nota, 2), tentativa=k + 1), dst.read_bytes())
        if nota == 0:
            break
    dst.write_bytes(best[2])
    return best[1]


def limpa(x, sr):
    """Tira a silaba que o modelo as vezes comeca depois da frase e corta no meio; suaviza as pontas para nao dar tranco."""
    n = int(.01 * sr)
    k = len(x) // n
    alto = 20 * np.log10(np.sqrt((x[:k * n].reshape(k, n) ** 2).mean(1)) + 1e-6) > -42
    if k > 60 and alto[-3:].any() and np.sqrt((x[-3 * n:] ** 2).mean()) > .04:  # acaba alto, sem morrer: foi cortado
        i = k - 1
        while i > 0 and not (~alto[max(0, i - 15):i]).all():
            i -= 1
        if 0 < k - i < 30:  # pedaco menor que .3 s depois de uma pausa
            j = i - 1
            while j > 0 and not alto[j]:
                j -= 1
            x = x[:(j + 6) * n]
    x, f = x.copy(), int(.012 * sr)
    x[:f] *= np.linspace(0, 1, f)
    x[-f:] *= np.linspace(1, 0, f)
    return x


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
        ref = referencia(quem, tom, narrador)
        chave = ["v5", quem, tom, voz(texto), c.get("semente", 1), FILTRO.get(quem), TOM.get(tom, -17)]
        h = hashlib.sha256(ref.read_bytes() + json.dumps(chave).encode()).hexdigest()[:12]
        f, j = tmp / f"{h}.wav", tmp / f"{h}.json"
        if not j.exists():
            j.write_text(json.dumps(fala(quem, texto, tom, f, c.get("semente", 1), narrador=narrador), ensure_ascii=False))
        r = dict(cena=c["id"], quem=quem, tom=tom, texto=texto, **json.loads(j.read_text()))
        print(f"  {r['cena']} {quem}/{tom}: semelhanca {r['semelhanca']} tom {r['semitons']} {r['erros'] or 'ok'} ({r['tentativa']}x)", flush=True)
        ruim.append(r)
        x, sr = sf.read(f)
        if peda:
            peda.append(np.zeros(int(.16 * sr)))
        peda.append(limpa(x, sr))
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
    if len(sys.argv) < 3:  # relatorio para o agente diretor-voz
        (case / "work/voz.json").write_text(json.dumps([x for r in ruins.values() for x in r], ensure_ascii=False, indent=1))
    print("A conferir:", [(x["cena"], x["tom"], x["semelhanca"], x["semitons"], x["erros"]) for r in ruins.values() for x in r if x["nota"] > 0] or "nada")
