#!/usr/bin/env python3
"""Comando unico. Ex.: dossier.py all --case casos/meu-caso [--auto]"""
import argparse, importlib.util, shutil, subprocess
from common import *

TOOLS = ["ffmpeg", "ffprobe", "node", "npm", "python3", "git", "tesseract", "yt-dlp"]
MODS = dict(jsonschema="jsonschema", sherpa_onnx="sherpa-onnx", piper="piper-tts", numpy="numpy", scipy="scipy", PIL="pillow", soundfile="soundfile", num2words="num2words", faster_whisper="faster-whisper", torch="torch", qwen_tts="qwen-tts")


def audit(case, install=False):
    miss = [t for t in TOOLS if not shutil.which(t)]
    pmiss = [p for m, p in MODS.items() if not importlib.util.find_spec(m)]
    print("Programas ok:", ", ".join(t for t in TOOLS if t not in miss))
    print("Programas faltando:", ", ".join(miss) or "nenhum", "(tesseract e yt-dlp sao opcionais)" if miss else "")
    print("Bibliotecas faltando:", ", ".join(pmiss) or "nenhuma")
    import video, voice
    print("Navegador do Remotion:", video.browser() or "nao achado: o Remotion baixa sozinho se a rede deixar")
    voice.scan(case)
    if install and pmiss:
        base = [sys.executable, "-m", "pip", "install", "-q", "--break-system-packages"]
        if "num2words" in pmiss:  # a dependencia docopt so serve para a linha de comando e falha em alguns sistemas
            pmiss.remove("num2words")
            subprocess.run([*base, "--no-deps", "num2words"], check=True)
        if pmiss:
            subprocess.run([*base, *pmiss], check=True)
    if install:
        video.workspace()
        print("Instalado")
    if [t for t in miss if t not in ("tesseract", "yt-dlp", "git")]:
        die("falta programa obrigatorio")


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("cmd", choices=["new", "audit", "install", "check", "review", "approve", "voice-test", "voice", "audio", "preview", "preflight", "approve-look", "render", "qa", "all"])
    p.add_argument("--case", required=True)
    p.add_argument("--auto", action="store_true", help="modo automatico: nao espera aprovacao do roteiro")
    p.add_argument("--test", action="store_true", help="deixa renderizar com a voz de rascunho, so para teste")
    p.add_argument("--force", action="store_true", help="refaz a voz de todas as cenas")
    a = p.parse_args()
    case = Path(a.case).resolve()
    import script_tools as st
    if a.cmd == "new":
        for d in ("research", "script", "assets/sfx", "assets/voice", "out", "work"):
            (case / d).mkdir(parents=True, exist_ok=True)
        if not (case / "research/sources.json").exists():
            wj(case / "research/sources.json", {"case": case.name, "sources": [], "facts": []})
        if not (case / "script/narration.json").exists():
            shutil.copy(SKILL / "assets/narration.example.json", case / "script/narration.json")
        return print("Criado:", case)
    if not case.is_dir():
        die(f"pasta nao existe: {case}")
    if a.cmd in ("audit", "install"):
        return audit(case, a.cmd == "install")
    import audio, qa, review, video, voice
    nar, err, warn = st.validate(case)
    for w in warn:
        print("aviso:", w)
    if err:
        die("roteiro reprovado:\n  - " + "\n  - ".join(err))
    st.draft(case, nar, warn)
    if a.cmd == "check":
        return print("Roteiro valido. Rascunho: script/script_draft.md")
    if a.cmd == "review":
        sys.exit(0 if review.script_gate(case) else 2)
    if a.cmd == "approve-look":
        return review.approve_look(case)
    if a.cmd == "approve":
        if not review.script_gate(case):
            die("roteiro reprovado na revisao: corrija antes de aprovar")
        st.approve(case, "usuario")
        return print("Roteiro aprovado")
    if a.auto and not st.approved(case):
        st.approve(case, "automatico")
    if not st.approved(case):
        die("roteiro sem aprovacao. Mostre script/script_draft.md ao usuario; depois rode approve, ou use --auto no modo automatico")
    if a.cmd in ("voice", "voice-test", "all") and not review.script_gate(case):
        die("voz bloqueada: o roteiro nao passou na revisao. Corrija o que reprovou e rode review")
    if a.cmd == "voice-test":  # uma cena so, para ouvir antes de gerar tudo
        return voice.test(case)
    if a.cmd == "render":
        video.build(case)
        review.render_gate(case, a.test)
        video.render(case)
        sys.exit(0 if qa.run(case) else 2)
    if a.cmd in ("voice", "all"):
        voice.run(case, a.force)
    if a.cmd in ("audio", "preview", "preflight", "all"):
        video.build(case)  # antes do audio: os efeitos seguem os cortes
    if a.cmd in ("audio", "all"):
        audio.run(case)
    if a.cmd == "preview":
        video.preview(case)
    if a.cmd in ("preflight", "all") and not review.preflight(case):
        sys.exit(2)
    if a.cmd == "qa" and not qa.run(case):
        sys.exit(2)


if __name__ == "__main__":
    main()
