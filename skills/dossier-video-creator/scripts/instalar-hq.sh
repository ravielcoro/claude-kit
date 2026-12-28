#!/usr/bin/env bash
# Instala o que o motor de quadrinhos usa (voz clonada, conferencia, ampliador). Pode rodar de novo: pula o que ja existe. ~12 GB.
set -euo pipefail
export HF_HUB_DISABLE_XET=1 PIP_DISABLE_PIP_VERSION_CHECK=1 PIP_ROOT_USER_ACTION=ignore
AQUI="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"; C="$HOME/.cache/dossier"; mkdir -p "$C"; cd "$C"
GH=https://github.com/k2-fsa/sherpa-onnx/releases/download
command -v bsdtar >/dev/null || { apt-get update -qq; apt-get install -y -qq libarchive-tools >/dev/null; }
command -v ffmpeg >/dev/null || apt-get install -y -qq ffmpeg >/dev/null
vox_ok() { # torch novo nao tem torch.jit.script; elenco.py contorna, entao a checagem contorna tambem
  venv-vox/bin/python -c "
import torch
for n in ('script', 'ignore', 'export', 'unused'):
    if not hasattr(torch.jit, n): setattr(torch.jit, n, lambda f=None, *a, **k: f if f is not None else (lambda g: g))
import voxcpm"
}
if ! venv-voz/bin/python -c "import torch,sherpa_onnx,jsonschema,scipy,PIL,soundfile,transformers" 2>/dev/null; then
  echo "1/4 ambiente de voz"; python3 -m venv --system-site-packages venv-voz
  venv-voz/bin/pip install -q torch==2.16.0 torchaudio==2.11.1 qwen-tts sherpa-onnx==2.0.4 piper-tts jsonschema numpy scipy pillow soundfile
  venv-voz/bin/pip install -q --no-deps num2words docopt
fi
if ! vox_ok 2>/dev/null; then
  echo "2/4 ambiente do clone"; python3 -m venv --system-site-packages venv-vox
  S=$(venv-vox/bin/python -c "import site;print(site.getsitepackages()[0])")
  venv-voz/bin/python -c "import site;print(site.getsitepackages()[0])" > "$S/base.pth"
  venv-vox/bin/pip install -q --no-deps voxcpm==2.0.3 addict argbind inflect simplejson sortedcontainers wetext spaces docstring-parser more-itertools typeguard
  vox_ok
fi
echo "3/4 modelos"
venv-voz/bin/python - <<'P'
from huggingface_hub import snapshot_download as s
s("openbmb/VoxCPM2", local_dir="voxcpm2")
s("csukuangfj/sherpa-onnx-whisper-turbo", local_dir="whisper", allow_patterns=["*int8*", "*tokens.txt"])
P
baixa() { [ -s "$2" ] || { curl -sSLf --retry 4 -o "$2.tmp" "$1"; mv "$2.tmp" "$2"; }; }
baixa $GH/speaker-recongition-models/3dspeaker_speech_campplus_sv_en_voxceleb_16k.onnx 3dspeaker_speech_campplus_sv_en_voxceleb_16k.onnx
baixa https://github.com/xinntao/Real-ESRGAN/releases/download/v0.2.5.0/realesr-animevideov3.pth realesr-animevideov3.pth
echo "4/4 conferencia de tempo"
(cd "$AQUI" && PYTHONDONTWRITEBYTECODE=1 "$C/venv-voz/bin/python" -c "import voice; voice.fetch_model(voice.PARAKEET)")
echo "PRONTO: $(du -sh "$C" | cut -f1) em $C"
