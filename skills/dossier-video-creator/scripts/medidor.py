"""Mede se uma fala ainda soa como a voz de referencia: semelhanca (0 a 1), tom em semitons e volume."""
from pathlib import Path
import numpy as np, sherpa_onnx, voice

_e, _c = None, {}


def marca(x):
    global _e
    if _e is None:
        _e = sherpa_onnx.SpeakerEmbeddingExtractor(sherpa_onnx.SpeakerEmbeddingExtractorConfig(model=str(Path.home() / ".cache/dossier/3dspeaker_speech_campplus_sv_en_voxceleb_16k.onnx"), num_threads=2))
    s = _e.create_stream()
    s.accept_waveform(16000, x)
    s.input_finished()
    v = np.array(_e.compute(s))
    return v / np.linalg.norm(v)


def tom_hz(x):
    r = []
    for i in range(0, len(x) - 1024, 512):
        w = x[i:i + 1024]
        if (w ** 2).mean() > 1e-4:
            a = np.correlate(w, w, "full")[1023:]
            k = 40 + int(a[40:230].argmax())
            if a[k] > .5 * a[0]:
                r.append(16000 / k)
    return float(np.median(r)) if len(r) > 5 else 0.


def dados(f):
    x = voice.pcm(f)
    return marca(x), tom_hz(x)


def compara(ref, f):
    ref = str(ref)
    if ref not in _c:
        _c[ref] = dados(ref)
    (a, ta), (b, tb) = _c[ref], dados(f)
    return {"semelhanca": round(float(a @ b), 2), "semitons": round(12 * float(np.log2(tb / ta)), 1) if ta and tb else None}
