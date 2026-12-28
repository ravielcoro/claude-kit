#!/usr/bin/env python3
"""Video de historia em quadrinhos, com o mesmo motor de voz, trilha e render do dossie.

  hq.py mapa   --case assets/<caso> [--ok]         cada quadro com a frase que toca nele; --ok libera a voz depois de revisar
  hq.py teste  --case assets/<caso> [--inicio 0]   20 s em 720p com som, para sentir antes do render
  hq.py voz    --case assets/<caso> [--rascunho]   narra e mede o tempo de cada palavra
  hq.py montar --case assets/<caso>                recorta os quadros, monta as tomadas e mixa o som
  hq.py previa --case assets/<caso>                um quadro de cada tomada em work/preview
  hq.py render --case assets/<caso>                video final 1080x1920 e relatorio em out/

O caso precisa de roteiro.json e paginas/01.jpg... Se a pagina foi ampliada, "escala" diz quantas vezes."""
import argparse, difflib, hashlib, os, subprocess
from common import *

TELA = 1.12  # sobra de imagem para a camera se mexer sem perder nitidez


def base(case):
    d = rj(case / "roteiro.json") or die("falta roteiro.json")
    wj(case / "script/narration.json", dict(title=d["titulo"], target_duration_s=d.get("alvo_s"), fiction=True, trilha_lufs=d.get("trilha_lufs", -30), scenes=[
        dict(id=c["id"], voiceover_pt=c["fala"], overlay_style="none", on_screen_title="", mood=c.get("clima", "acao"), hold_s=c.get("pausa", 0), sfx=c.get("sfx", []),
             **({"tts_text": c["fala_tts"]} if c.get("fala_tts") else {}), **({"tts_seed": c["semente"]} if c.get("semente") else {})) for c in d["cenas"]]))
    return d


def acha(words, frase, depois, onde):
    """Indice da palavra em que a frase comeca, a partir da ultima troca."""
    n = lambda t: re.sub(r"[^\w]", "", t.lower())
    p = [n(x) for x in frase.split()]
    for i in range(depois, len(words) - len(p) + 1):
        if [n(w["t"]) for w in words[i:i + len(p)]] == p:
            return i
    die(f"{onde}: a fala nao tem {frase!r}")


def grupos(words, fim):
    """Legenda em blocos curtos, que quebram na pontuacao."""
    out, cur = [], []
    for i, w in enumerate(words):
        cur.append(w)
        n = sum(len(x["t"]) + 1 for x in cur)
        nx = words[i + 1]["t"] if i + 1 < len(words) else ""
        if not nx or w["t"][-1] in ".?!:" or (w["t"][-1] == "," and n > 9) or n + len(nx) > (31 if len(nx) <= 7 and nx[-1:] in ".?!,:" else 25):
            out.append(cur)
            cur = []
    return [dict(a=g[0]["at"], b=min(out[k + 1][0]["at"] if k + 1 < len(out) else fim, g[-1]["at"] + 1.3), words=g) for k, g in enumerate(out)]


def recorte(case, pub, nome, t, esc):
    from PIL import Image, ImageEnhance, ImageFilter, ImageOps
    x, y, w, h = t["r"]
    im = Image.open(case / f"paginas/{t['pg']:02d}.jpg").convert("RGB")
    if x + w > im.width / esc + 1 or y + h > im.height / esc + 1:
        die(f"{nome}: recorte passa da pagina")
    im = im.crop([round(v * esc) for v in (x, y, x + w, y + h)])
    a, pan = w / h, t.get("mov") in ("direita", "esquerda")
    if t.get("inteira"):              # pagina toda visivel, com o letreiro dela: longe da marca e da descricao do TikTok
        W0, H0 = 860, round(860 / a)
        iw, ih, full, top = W0, H0, False, 248
    elif a < .68:                       # quadro alto: tela cheia
        W0, H0, full, top = W, H, True, 0
        iw, ih = max(W0, H0 * a), max(H0, W0 / a)
    else:
        W0 = 984
        H0 = 1010 if pan else round(min(1040, max(480, W0 / a)))
        iw, ih = max(W0, H0 * a), max(H0, W0 / a)
        full, top = False, round(828 - H0 / 2)
    k = min(1, iw * TELA / im.width)
    im.resize((round(im.width * k), round(im.height * k)), Image.LANCZOS).save(pub / f"{nome}.jpg", quality=93, subsampling=0)
    bg = ImageOps.fit(im, (270, 480)).filter(ImageFilter.GaussianBlur(7))
    ImageEnhance.Brightness(bg).enhance(.72).resize((1240, 2200), Image.BICUBIC).save(pub / f"{nome}_bg.jpg", quality=86)
    return dict(kind="image", src=f"{nome}.jpg", bg=f"{nome}_bg.jpg", full=full, layout="full" if full else "quadro", w=W0, h=H0, top=top, imgW=round(iw, 1), imgH=round(ih, 1), zoom=round(iw / w, 1))


def checa(case):
    """Erro de roteiro que o programa enxerga sozinho, antes de gastar com voz. Gosto continua sendo de gente."""
    d, ruim, aviso = base(case), [], []
    C = d["cenas"]
    pal = [len(c["fala"].split()) for c in C]
    tot = sum(pal)
    marca = " ".join(c.get("fala_voz", "") for c in C)
    k = (d.get("alvo_s") or 140) / 140  # video mais longo a pedido do dono: o limite cresce junto
    (ruim if tot > 440 * k or tot < 200 * k else aviso if not 320 * k <= tot <= 410 * k else []).append(f"{tot} palavras: o alvo e {340 * k:.0f} a {400 * k:.0f}")
    if len(re.split(r"[.!?]", C[0]["fala"])[0].split()) > 14:
        ruim.append("gancho: a primeira frase passa de 14 palavras")
    tudo = " ".join(c["fala"] for c in C).lower()
    for w in ("curte", "comenta", "compartilha"):
        if not re.search(rf"\b{w}\b", tudo):
            ruim.append(f"falta {w!r}: todo video pede curte, comenta e compartilha")
    if not re.search(r"\?[^?]{0,40}\bcomenta\b", tudo):
        ruim.append("falta pergunta de opiniao sobre a historia logo antes de 'comenta aí'")
    if d.get("continua"):
        if "ontinua na parte" not in C[-1]["fala"]:
            ruim.append("o final nao diz 'continua na parte X'")
    if len(re.findall("<grito>", marca)) > 5 * k:
        ruim.append("gritos demais")
    if re.search(r"[\U0001F000-\U0001FAFF\u2600-\u27BF]", marca):
        ruim.append("emoji no roteiro")
    ant = None
    for c in C:
        v = c.get("fala_voz", "")
        tons = re.findall(r"<(\w+)>", v)
        if set(tons) - {"base", "deboche", "anima", "grito", "serio"}:
            ruim.append(f"{c['id']}: tom desconhecido {tons}")
        if len(set(tons)) > 3:
            ruim.append(f"{c['id']}: mais de 3 tons")
        for q, antes in ((m[1], v[max(0, m.start() - 160):m.start()]) for m in re.finditer(r"\[(\w+)", v)):
            nome = {"vilao": "tampinha|vilão|homem psíquico", "vermelha": "vermelha"}.get(q, q)
            if not re.search(nome, antes, re.I) and q != "vigia":
                ruim.append(f"{c['id']}: a fala de {q} entra sem dizer quem fala")
        for f in re.split(r"[.!?]", c["fala"]):
            if len(f.split()) > 28:
                aviso.append(f"{c['id']}: frase de {len(f.split())} palavras")
        for i, t in enumerate(c["tomadas"]):
            k = (t["pg"], *t["r"])
            if k == ant:
                ruim.append(f"{c['id']}_{i}: mesmo recorte duas vezes seguidas")
            ant = k
    for x in ruim:
        print("  REPROVADO", x)
    for x in aviso:
        print("  aviso", x)
    print("Roteiro:", "REPROVADO" if ruim else "sem erro de regra")
    return not ruim


def srt(case, cenas):
    st = lambda s: "%02d:%02d:%02d,%03d" % (s // 3600, s % 3600 // 60, s % 60, s * 1000 % 1000)
    L = [((c["from"] + x["from"]) / FPS, (c["from"] + x["to"]) / FPS, " ".join(w["t"] for w in x["words"])) for c in cenas for x in c["captions"]]
    (case / "out").mkdir(exist_ok=True)
    (case / "out/legendas.srt").write_text("\n".join(f"{i}\n{st(a)} --> {st(b)}\n{t}\n" for i, (a, b, t) in enumerate(L, 1)), "utf-8")


def teste(case, ini, dur=20):
    import video
    tot = rj(case / "work/props.json")["total"]
    a, tmp, out = round(ini * FPS), case / "work/teste_mudo.mp4", case / "out/teste_720p.mp4"
    out.parent.mkdir(exist_ok=True)
    video.node(case, "--range", a, min(a + dur * FPS, tot) - 1, tmp)
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(tmp), "-ss", str(ini), "-i", str(case / "assets/mix.wav"), "-map", "0:v", "-map", "1:a", "-c:v", "copy", "-c:a", "aac", "-shortest", str(out)], check=True)
    print("Teste:", out)


def selo(case):
    return hashlib.sha256((case / "roteiro.json").read_bytes()).hexdigest()


def mapa(case):
    """Folhas com cada quadro e a frase que toca em cima dele. Barato: nao precisa de voz."""
    from PIL import Image, ImageDraw, ImageFont
    d, L = base(case), []
    esc = d.get("escala", 1)
    for c in d["cenas"]:
        w = [dict(t=x) for x in c["fala"].split()]
        cut = [0]
        for t in c["tomadas"][1:]:
            cut.append(acha(w, t["na"], cut[-1], c["id"]) if t.get("na") else min(len(w) - 1, cut[-1] + max(1, (len(w) - cut[-1]) // 2)))
        if c.get("texto"):
            acha(w, c["texto_em"], 0, c["id"])
        for i, t in enumerate(c["tomadas"]):
            L.append((f"{c['id']}_{i}", " ".join(x["t"] for x in w[cut[i]:(cut + [len(w)])[i + 1]]), t))
    fonte = next((x for x in (Path("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"), Path("/Library/Fonts/Arial.ttf")) if x.exists()), None)
    f = ImageFont.truetype(str(fonte), 15) if fonte else ImageFont.load_default(15)  # a padrao nao tem acento
    (case / "work").mkdir(exist_ok=True)
    for b in range(0, len(L), 15):
        g = Image.new("RGB", (1650, 1000), "white")
        dr = ImageDraw.Draw(g)
        for m, (nome, fala, t) in enumerate(L[b:b + 15]):
            x, y, r = m % 5 * 330, m // 5 * 333, [v * esc for v in t["r"]]
            im = Image.open(case / f"paginas/{t['pg']:02d}.jpg").convert("RGB").crop((r[0], r[1], r[0] + r[2], r[1] + r[3]))
            im.thumbnail((320, 240))
            g.paste(im, (x, y))
            ln = [""]
            for z in f"{nome}: {fala}".split():
                ln.append(z) if dr.textlength(ln[-1] + " " + z, f) > 315 else ln.__setitem__(-1, (ln[-1] + " " + z).strip())
            dr.multiline_text((x + 3, y + 243), "\n".join(ln[:5]), fill="black", font=f)
        g.save(case / f"work/mapa_{b // 15 + 1}.jpg", quality=88)
    print(f"{len(L)} quadros em work/mapa_*.jpg. Olhe todos; aprovado o roteiro, rode mapa --ok")


def montar(case):
    import audio
    d, tm = base(case), rj(case / "script/timing.json") or die("rode a voz antes")
    pub = case / "work/public"
    pub.mkdir(parents=True, exist_ok=True)
    fr, cenas, n, usados = lambda s: round(s * FPS), [], 0, set()
    for c, r in zip(d["cenas"], tm["scenes"]):
        a, dur, ws, tom = fr(r["start"]), fr(r["end"]) - fr(r["start"]), r["words"], c["tomadas"]
        cut, idx = [0], 0
        for i, t in enumerate(tom[1:], 1):
            if t.get("na"):
                idx = acha(ws, t["na"], idx, c["id"])
                at = fr(ws[idx]["at"]) - a - 2
            else:
                quer = cut[-1] + (dur - cut[-1]) / (len(tom) - i + 1)
                at = min((fr(w["at"]) - a - 2 for w in ws[1:]), key=lambda m: abs(m - quer))
            cut.append(max(cut[-1] + 12, at))
        cut.append(dur)
        shots = []
        for i, t in enumerate(tom):
            v = recorte(case, pub, f"{c['id']}_{i}", t, d.get("escala", 1))
            usados |= {v["src"], v["bg"]}
            enter = t.get("entra") or ("cut" if i == 0 or n % 3 else "whip")
            shots.append(dict(v, enter=enter, som=t.get("som"), mov="parada" if t.get("inteira") else t.get("mov") or ("recuar" if n % 2 else "aproximar"), **{"from": cut[i], "dur": cut[i + 1] - cut[i]}))
            n += 1
        caps = [dict(**{"from": max(0, fr(g["a"]) - a - 2), "to": min(dur, fr(g["b"]) - a - 2)}, words=[dict(t=w["t"], at=max(0, fr(w["at"]) - a - 2)) for w in g["words"]])
                for g in grupos(ws, min(r["voice_end"] + .5, r["end"] + .07))]
        for i, t in enumerate(tom):
            if t.get("inteira"):  # legenda sobe para nao tapar o letreiro da pagina
                for g in caps:
                    g["alta"] = g.get("alta") or cut[i] - 3 <= g["from"] < cut[i + 1]
        cards = []
        if c.get("texto"):
            at = max(0, fr(ws[acha(ws, c["texto_em"], 0, c["id"])]["at"]) - a - 2)
            cards.append(dict(text=c["texto"], at=at, dur=max(56, cut[1] - at) if c.get("texto_longo") else 56))
        if c.get("texto_fim"):
            at = fr(r["voice_end"]) - a - 20
            cards.append(dict(text=c["texto_fim"], at=at, dur=dur - at + 30))
        cenas.append(dict(id=c["id"], dur=dur, style="none", shots=shots, captions=caps, cards=cards, **{"from": a}))
    marca = dict(nome=d.get("perfil", ""), selo=d.get("selo", ""))
    if (case / "logo.png").exists():  # foto do perfil do dono, fora do git
        from PIL import Image
        Image.open(case / "logo.png").convert("RGB").resize((312, 312), Image.LANCZOS).save(pub / "logo.png")
        marca["logo"] = "logo.png"
        usados.add("logo.png")
    for f in pub.iterdir():
        if f.name not in usados:
            f.unlink()
    wj(case / "work/props.json", dict(comp="HQ", brand=marca, total=cenas[-1]["from"] + cenas[-1]["dur"], scenes=cenas))
    nar = rj(case / "script/narration.json")
    for s, c in zip(nar["scenes"], cenas):
        s["overlay_at"] = c["cards"][0]["at"] / FPS if c["cards"] else 0
    wj(case / "script/narration.json", nar)
    audio.run(case)
    srt(case, cenas)
    todas = [(f"{c['id']}_{i}", x) for c in cenas for i, x in enumerate(c["shots"])]
    print(f"{len(cenas)} cenas, {len(todas)} tomadas, {cenas[-1]['from'] / FPS + cenas[-1]['dur'] / FPS:.1f}s")
    for rot, x in todas:
        s = x["dur"] / FPS
        if s > 5.5 or s < .6:
            print(f"  aviso {rot}: tomada de {s:.1f}s")


def confere(case):
    import numpy as np, qa, voice
    f, tm, pr = case / "out/final_9x16.mp4", rj(case / "script/timing.json"), rj(case / "work/props.json")
    linhas = []
    ck = lambda nome, ok, info: linhas.append((ok, nome, info))
    p = json.loads(subprocess.check_output(["ffprobe", "-v", "error", "-show_streams", "-of", "json", str(f)]))["streams"]
    v, a = (next(s for s in p if s["codec_type"] == k) for k in ("video", "audio"))
    ck("Formato", (v["width"], v["height"], v["codec_name"], v["pix_fmt"], a["codec_name"]) == (W, H, "h264", "yuv420p", "aac"), f"{v['width']}x{v['height']} {v['codec_name']}/{a['codec_name']}")
    dv, da = float(v["duration"]), float(a["duration"])
    ck("Duração de vídeo e áudio", abs(dv - da) < .12 and abs(dv - tm["total"]) < .2, f"{dv:.2f}s / {da:.2f}s")
    ouvi = voice.transcribe(f)
    caps = [(w["t"], (s["from"] + w["at"]) / FPS) for s in pr["scenes"] for c in s["captions"] for w in c["words"]]
    sm = difflib.SequenceMatcher(None, [voice.norm(t) for t, _ in caps], [voice.norm(h[0]) for h in ouvi], autojunk=False)
    dif = [caps[i + k][1] - ouvi[j + k][1] for i, j, m in sm.get_matching_blocks() for k in range(m)]
    ck("Fala igual ao roteiro", sm.ratio() > .85, f"{sm.ratio():.0%}")
    ck("Legenda junto com a voz", np.percentile(np.abs(dif), 90) < .35, f"90% abaixo de {np.percentile(np.abs(dif), 90) * 1000:.0f} ms")
    preto = [m for m in re.findall(r"black_start:([\d.]+)", qa.ff("-i", f, "-vf", "blackdetect=d=0.25:pix_th=0.04", "-an", "-f", "null", "-")) if .1 < float(m) < dv - 1]
    parado = re.findall(r"freeze_start: ([\d.]+)", qa.ff("-i", f, "-vf", "scale=270:-2,freezedetect=n=0.0003:d=1.5", "-an", "-f", "null", "-"))
    ck("Sem tela preta", not preto, ", ".join(preto) or "ok")
    ck("Sem imagem congelada", not parado, ", ".join(parado) or "ok")
    L, P = qa.lufs(f), qa.peak(f)
    ck("Volume", -16 <= L <= -12.5, f"{L} LUFS")
    ck("Pico", P <= -.5, f"{P} dBTP")
    vo = voice.pcm(case / "assets/voice_track.wav")
    k = len(vo) // 1600
    e = np.sqrt((vo[:k * 1600].reshape(k, 1600) ** 2).mean(1))
    m = -16 - qa.lufs_part(case / "assets/ambience_ducked.wav", e > e.max() * .08)
    ck("Voz acima da trilha", m >= 12, f"{m:.0f} dB")
    baixo, mudo = [], []
    tr = voice.pcm(case / "assets/ambience_ducked.wav")
    db = lambda x: 20 * np.log10(np.sqrt((x ** 2).mean()) + 1e-9)
    clima = {c["id"]: c.get("clima") for c in rj(case / "roteiro.json")["cenas"]}
    for r in tm["scenes"]:  # cena por cena: trilha muda tambem reprova
        i, j = int(r["voice_start"] * 16000), int(r["voice_end"] * 16000)
        x = db(vo[i:j]) - db(tr[i:j])
        if clima[r["id"]] != "silencio":
            (baixo if x < 10 else mudo if x > 24 else []).append(f"{r['id']} {x:.0f} dB")
    ck("Trilha não briga com a voz", not baixo, ", ".join(baixo) or "ok")
    ck("Trilha não some", not mudo, ", ".join(mudo) or "ok")
    ck("Tamanho", f.stat().st_size < 250e6, f"{f.stat().st_size / 1e6:.0f} MB")
    ok = all(x[0] for x in linhas)
    md = f"# Conferência: {'APROVADO' if ok else 'REPROVADO'}\n\n| | Item | Medida |\n|---|---|---|\n" + "".join(f"| {'OK' if o else 'REPROVADO'} | {n} | {i} |\n" for o, n, i in linhas)
    (case / "out/qa_report.md").write_text(md, "utf-8")
    print(md)
    return ok


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("cmd", choices=["checa", "mapa", "teste", "voz", "montar", "previa", "render", "confere"])
    p.add_argument("--case", required=True)
    p.add_argument("--rascunho", action="store_true")
    p.add_argument("--ok", action="store_true")
    p.add_argument("--inicio", type=float, default=0)
    a = p.parse_args()
    case = Path(a.case).resolve()
    import video, voice
    if a.cmd == "checa":
        sys.exit(0 if checa(case) else 2)
    elif a.cmd == "teste":
        teste(case, a.inicio)
    elif a.cmd == "mapa":
        bom = checa(case)
        mapa(case)
        if a.ok and not bom:
            die("conserte os itens reprovados antes de liberar a voz")
        if a.ok:
            wj(case / "work/aprovado.json", dict(roteiro=selo(case)))
            print("Voz liberada para este roteiro")
    elif a.cmd == "voz":
        if not a.rascunho and (rj(case / "work/aprovado.json") or {}).get("roteiro") != selo(case):
            die("roteiro sem revisao: olhe o mapa, aprove com hq.py mapa --ok e so depois grave")
        os.environ["DOSSIER_VOICE"] = "rascunho" if a.rascunho else os.environ.get("DOSSIER_VOICE", "elenco")
        base(case)
        voice.run(case)
    elif a.cmd == "montar":
        montar(case)
    elif a.cmd == "previa":
        video.preview(case)
    elif a.cmd == "render":
        (case / "out").mkdir(exist_ok=True)
        video.render(case)
        sys.exit(0 if confere(case) else 2)
    else:
        sys.exit(0 if confere(case) else 2)


if __name__ == "__main__":
    main()
