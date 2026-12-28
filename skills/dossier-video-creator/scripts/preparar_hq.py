#!/usr/bin/env python3
"""Prepara um caso de quadrinho: abre o .cbr/.cbz, amplia as paginas 4x (Real-ESRGAN) e monta as partes com voz e logo.

  preparar_hq.py <caso> <arquivo.cbr> [--partes 2] [--voz ../voz-narrador]

Cria assets/<caso>/original (paginas para leitura), assets/<caso>/paginas (ampliadas) e assets/<caso>-pN com paginas, vozes e logo.
Tudo fica em assets/, fora do git: paginas da HQ e voz do dono nunca vao para o repositorio."""
import argparse, shutil, subprocess, sys, tempfile
from pathlib import Path


def amplia(orig, dest):
    import numpy as np, torch
    from PIL import Image
    from torch import nn
    b = [nn.Conv2d(3, 64, 3, 1, 1), nn.PReLU(64)]
    for _ in range(16):
        b += [nn.Conv2d(64, 64, 3, 1, 1), nn.PReLU(64)]
    rede = nn.Module()
    rede.body = nn.ModuleList(b + [nn.Conv2d(64, 48, 3, 1, 1)])
    rede.load_state_dict(torch.load(Path.home() / ".cache/dossier/realesr-animevideov3.pth", map_location="cpu", weights_only=True)["params"])
    sobe = nn.PixelShuffle(4)

    def passa(x):
        o = x
        for c in rede.body:
            o = c(o)
        return sobe(o) + nn.functional.interpolate(x, scale_factor=4, mode="nearest")
    for f in orig:
        o = dest / f.name
        if o.exists():
            continue
        a = torch.from_numpy(np.asarray(Image.open(f).convert("RGB")).copy()).permute(2, 0, 1)[None].float() / 255
        H, out = a.shape[2], []
        with torch.no_grad():
            for y in range(0, H, 256):
                y0, y1 = max(0, y - 24), min(H, y + 280)
                out.append(passa(a[:, :, y0:y1])[:, :, (y - y0) * 4:(min(H, y + 256) - y0) * 4])
        Image.fromarray((torch.cat(out, 2)[0].permute(1, 2, 0).clamp(0, 1) * 255).byte().numpy()).save(o, quality=93)
        print("ampliada", f.name, flush=True)


def main():
    from PIL import Image
    p = argparse.ArgumentParser()
    p.add_argument("caso"), p.add_argument("arquivo")
    p.add_argument("--partes", type=int, default=2)
    p.add_argument("--voz", default="../voz-narrador")
    p.add_argument("--so", type=int, help="so as primeiras N paginas (ensaio)")
    a = p.parse_args()
    base, voz = Path("assets") / a.caso, Path(a.voz)
    if not (voz / "narrador.flac").exists():
        sys.exit(f"ERRO: falta a voz em {voz}. Clone o repositorio privado voz-narrador ao lado do claude-kit.")
    orig, pag = base / "original", base / "paginas"
    orig.mkdir(parents=True, exist_ok=True), pag.mkdir(exist_ok=True)
    if not any(orig.glob("*.jpg")):
        with tempfile.TemporaryDirectory() as t:
            subprocess.run(["bsdtar", "-xf", str(Path(a.arquivo).resolve()), "-C", t], check=True)
            fs = sorted(f for f in Path(t).rglob("*") if f.suffix.lower() in (".jpg", ".jpeg", ".png", ".webp") and f.is_file() and not f.is_symlink() and "zconan" not in f.name.lower())  # propaganda do site
            for i, f in enumerate(fs[:a.so], 1):
                Image.open(f).convert("RGB").save(orig / f"{i:02d}.jpg", quality=95)
    fs = sorted(orig.glob("*.jpg"))
    print(len(fs), "paginas;", {Image.open(f).size for f in fs})
    amplia(fs, pag)
    for k in range(1, a.partes + 1):
        c = Path("assets") / f"{a.caso}-p{k}"
        (c / "vozes/tons").mkdir(parents=True, exist_ok=True)
        if not (c / "paginas").exists():
            (c / "paginas").symlink_to(pag.resolve(), target_is_directory=True)
        shutil.copyfile(voz / "logo.png", c / "logo.png")
        for f in [voz / "narrador.flac", voz / "deadpool.flac", *(voz / "tons").glob("*.flac")]:
            d = c / "vozes" / ("tons" if f.parent.name == "tons" else "")
            subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(f), "-ar", "48000", "-ac", "1", str(d / (f.stem + ".wav"))], check=True)
            shutil.copyfile(f.with_suffix(".txt"), d / (f.stem + ".txt"))
        for e in (".wav", ".txt"):  # tom base = o proprio narrador
            shutil.copyfile(c / f"vozes/narrador{e}", c / f"vozes/tons/base{e}")
        print("pronta", c)


main()
