"""Monta as propriedades do Remotion, renderiza por cena e junta com o audio."""
import glob, hashlib, shutil, subprocess
from common import *

MOVES = dict(aproximar=0, recuar=1, deslizar=2, fechar=3, parado=4)
MAX_SHOT = 3.2
ENTER = ["fade", "cut", "fade", "whip", "cut", "fade", "flash"]
GLUE = set("a o as os um uma de do da dos das em no na nos nas e que por para com até ao à se foi foram seu sua".split())


def split_caps(ws, end):
    """Uma frase por bloco, ate umas 84 letras (4 linhas), quebrando de preferencia na virgula."""
    out, cur = [], []
    for i, w in enumerate(ws):
        cur.append(dict(t=w["t"], at=w["at"]))
        if i + 1 == len(ws):
            break
        n = sum(len(x["t"]) + 1 for x in cur)
        nx = ws[i + 1]["t"]
        left = sum(len(x["t"]) + 1 for x in ws[i + 1:])
        glue = w["t"].lower() in GLUE or (w["t"][:1].isupper() and nx[:1].isupper() and w["t"][-1].isalnum())
        if w["t"][-1] in ".?!":
            cut = n > 9
        elif glue or left <= 14:  # nao separa nome proprio nem deixa palavra orfa
            cut = n + len(nx) > 104
        else:
            cut = n + len(nx) > 84 or (w["t"][-1] in ",:;" and n > 52)
        if cut:
            out.append(cur)
            cur = []
    if cur:
        out.append(cur)
    return [dict(a=c[0]["at"], b=out[k + 1][0]["at"] if k + 1 < len(out) else end, words=c) for k, c in enumerate(out)]


def cap_words(nar, s, r):
    """Legenda igual a fala (padrao) ou o resumo de legenda_curta, espalhado no tempo da fala."""
    if nar.get("caption_mode") != "curta" or not s.get("caption"):
        return r["words"]
    ws = s["caption"].split()
    span = (r["voice_end"] - r["voice_start"]) * .7
    return [dict(t=w, at=r["voice_start"] + span * i / len(ws)) for i, w in enumerate(ws)]


def prep_image(case, item, pub):
    """Foto com tom de TV antiga e o fundo desfocado, feitos uma vez so."""
    from PIL import Image, ImageEnhance, ImageFilter, ImageOps
    im = ImageOps.exif_transpose(Image.open(case / item["local_file"])).convert("RGB")
    im.thumbnail((2200, 3000))
    marks = item.get("marks")
    if not marks:  # print de materia fica com a cor original
        im = ImageEnhance.Contrast(ImageEnhance.Color(im).enhance(.74)).enhance(1.12)
    im.save(pub / f"{item['id']}.jpg", quality=91)
    bg = ImageOps.fit(im, (270, 480)).filter(ImageFilter.GaussianBlur(12))
    ImageEnhance.Brightness(bg).enhance(.3).resize((1080, 1920), Image.BICUBIC).save(pub / f"{item['id']}_bg.jpg", quality=85)
    return dict(kind="image", src=f"{item['id']}.jpg", bg=f"{item['id']}_bg.jpg", aspect=round(im.width / im.height, 4), marks=marks)


def backdrops(case, pub):
    """Fotos reais do caso (midia/fundos) que aparecem escurecidas atras dos recortes de jornal."""
    from PIL import Image, ImageEnhance, ImageFilter, ImageOps
    rights, res = rj(case / "midia/direitos.json", {}) or {}, []
    for f in sorted((case / "midia/fundos").glob("*.jpg")):
        d = rights.get(f"fundos/{f.name}") or {}
        if d.get("relacao") != "caso" or len(d.get("prova", "")) < 15 or not d.get("direitos") or not d.get("autor"):
            die(f"midia/fundos/{f.name}: preencha direitos, autor, relacao=caso e prova em midia/direitos.json (chave fundos/{f.name})")
        im = ImageOps.fit(Image.open(f).convert("L"), (1188, 2112), Image.LANCZOS, centering=(d.get("foco_x", .5), .5))
        im = ImageOps.autocontrast(im, cutoff=1).filter(ImageFilter.GaussianBlur(2.2))
        im = ImageOps.colorize(ImageEnhance.Brightness(im).enhance(.46), "#050404", "#efe6d8")
        im.save(pub / f"fundo_{f.stem}.jpg", quality=92)
        res.append((f"fundo_{f.stem}.jpg", f"{d['origem']} ({d['autor']}) {d.get('url', '')}".strip()))
    return res


def prep_video(case, item, pub, sid, start, need):
    """Corta o trecho, tira o audio, corrige a cor e cria a copia desfocada. Repete se o clipe for curto."""
    src = case / item["local_file"]
    if start and start >= (item.get("duration") or 1e9):
        die(f"{sid}: clip_start {start}s passa do fim de {item['id']}")
    st = src.stat()
    key = hashlib.sha256(f"3|{st.st_size}|{st.st_mtime_ns}|{start}|{need:.2f}".encode()).hexdigest()[:8]
    name = f"{item['id']}_{sid}_{key}"
    a, b = pub / f"{name}.mp4", pub / f"{name}_bg.mp4"
    if not (a.exists() and b.exists()):
        sharp = "scale='min(1920,iw)':-2,unsharp=3:3:0.4,eq=saturation=.78:contrast=1.1"
        flt = (f"[0:v]fps={FPS},setsar=1,split[x][y];[x]{sharp},format=yuv420p[a];"
               "[y]scale=270:480:force_original_aspect_ratio=increase,crop=270:480,gblur=sigma=12,colorchannelmixer=rr=.3:gg=.3:bb=.3,format=yuv420p[b]")
        # o corte vem antes da repeticao, senao a segunda volta comecaria do inicio do arquivo
        tmp = pub / f"{name}.cut.mkv"
        run = lambda *c: subprocess.run(["ffmpeg", "-v", "error", "-y", *map(str, c)], check=True)
        run("-ss", start, "-t", need, "-i", src, "-map", "0:v:0", "-an", "-c:v", "libx264", "-preset", "veryfast", "-crf", 14, tmp)
        o = ["-t", need, "-an", "-c:v", "libx264", "-preset", "veryfast", "-g", FPS, "-movflags", "+faststart"]
        run("-stream_loop", -1, "-i", tmp, "-filter_complex", flt, "-map", "[a]", *o, "-crf", 18, a, "-map", "[b]", *o, "-crf", 20, b)
        tmp.unlink()
    return dict(kind="video", src=a.name, bg=b.name, aspect=round(item["width"] / item["height"], 4))


def textures(pub):
    import numpy as np
    from PIL import Image, ImageFilter
    rng = np.random.default_rng(1)
    if not (pub / "grain.png").exists():
        g = rng.normal(128, 60, (560, 350)).clip(0, 255).astype("uint8")
        Image.fromarray(g).resize((700, 1120)).save(pub / "grain.png")
    if not (pub / "stamp.png").exists():  # tinta falhada do carimbo
        n = lambda h, w, r: np.asarray(Image.fromarray(rng.integers(0, 256, (h, w), "uint8")).resize((900, 500), Image.BICUBIC).filter(ImageFilter.GaussianBlur(r)), float)
        x = .55 * n(250, 450, .8) + .45 * n(20, 36, 3)
        al = np.clip((x - np.percentile(x, 4)) / 20, .25, 1) * 255
        im = np.zeros((500, 900, 4), "uint8")
        im[..., 3] = al
        Image.fromarray(im).save(pub / "stamp.png")


def layout_of(s, v):
    st, asked = s["overlay_style"], s.get("layout")
    if asked:
        return asked
    if v.get("marks"):
        return "print"
    if st in ("title_card", "cta"):
        return "blur"
    return "full" if st == "quote" or v.get("aspect", 1.5) < .75 else "band"


def word_at(s, r):
    """Quadro em que a voz diz a palavra do cartao (entra_na_palavra)."""
    n = lambda t: re.sub(r"\W", "", t.lower())
    w = next((w for w in r["words"] if n(w["t"]) == n(s["overlay_word"])), None) or die(f"{s['id']}: a fala nao tem a palavra {s['overlay_word']!r}")
    return max(0, round((w["at"] - r["start"]) * FPS) - 3)


def build(case):
    nar, tm = rj(case / "script/narration.json"), rj(case / "script/timing.json") or die("rode a voz antes")
    man = {x["id"]: x for x in rj(case / "research/media_manifest.json", {"items": []})["items"]}
    pub = case / "work/public"
    pub.mkdir(parents=True, exist_ok=True)
    textures(pub)
    fr = lambda s: round(s * FPS)
    scenes, credits, move, keep = [], [], 0, {"grain.png", "stamp.png"}
    back, nb = backdrops(case, pub), 0
    keep |= {x[0] for x in back}
    for n, (s, r) in enumerate(zip(nar["scenes"], tm["scenes"])):
        a, b = fr(r["start"]), fr(r["end"])
        dur, vis = b - a, []
        for m in aslist(s.get("media_ids")):
            it = man.get(m) or die(f"{s['id']}: midia {m} nao existe no manifesto")
            if not it["usable_in_render"]:
                die(f"{s['id']}: midia {m} nao esta liberada ({it['rights_class']}). Aprove no contact_sheet.html ou troque")
            if not it.get("label"):
                die(f"{s['id']}: midia {m} sem rotulo. Use: fetch_archive.py label --id {m} --text 'LUGAR · ANO'")
            if it.get("kind") == "video":
                v = prep_video(case, it, pub, s["id"], float((s.get("clip_start") or {}).get(m, 0)), dur / FPS + .5)
            else:
                v = prep_image(case, it, pub)
            keep |= {v["src"], v["bg"]}
            vis.append(dict(v, label=it["label"], focus=(s.get("focus") or {}).get(m), position=(s.get("position") or {}).get(m), caption=s.get("photo_caption")))
            if it["credit"] not in credits:
                credits.append(it["credit"])
        if not vis:
            die(f"{s['id']}: cena sem foto nem video. O motor nao desenha imagem: ponha midia real em media_ids")
        still = s["overlay_style"] in ("title_card", "cta", "quote") or any(layout_of(s, v) in ("polaroid", "print") for v in vis)
        k = max(len(vis), 1 if still else -(-dur // fr(MAX_SHOT)))
        marks = [fr(w["at"]) - a for w in r["words"][1:]]
        cut = [0]
        for i in range(1, k):  # corta junto com o comeco de uma palavra
            want = dur * i / k
            near = [m for m in marks if abs(m - want) < 24 and m - cut[-1] > 24]
            cut.append(min(near, key=lambda m: abs(m - want)) if near else round(want))
        cut.append(dur)
        if back and any(v.get("marks") for v in vis):  # um fundo por cena de recorte
            g, cred = back[nb % len(back)]
            nb += 1
            vis = [dict(v, bg=g, real=True) if v.get("marks") else v for v in vis]
            if cred not in credits:
                credits.append(cred)
        shots = []
        for i in range(k):
            v = vis[i % len(vis)]
            enter = s.get("transition") or ("cut" if n == 0 and i == 0 else ENTER[move % len(ENTER)])
            if i == 0 and enter == "whip":
                enter = "flash"  # cada cena e gravada separada: nao ha imagem anterior para empurrar
            lay = layout_of(s, v)
            again = v["kind"] == "image" and lay in ("band", "full") and not v.get("focus") and k > len(vis) and (-(-k // len(vis)) - 1 - i // len(vis)) % 2 == 0  # a ultima passada e a mais fechada
            shots.append(dict(v, zoom=1.38 if again else 1, layout=lay, enter=enter, trim=cut[i], **{"from": cut[i], "dur": cut[i + 1] - cut[i], "move": MOVES[s["move"]] if s.get("move") in MOVES else move % 4}))
            move += 1
        caps = [dict(**{"from": max(0, fr(c["a"]) - a - 2), "to": fr(c["b"]) - a - 2}, words=[dict(w, at=max(0, fr(w["at"]) - a - 2)) for w in c["words"]])
                for c in split_caps(cap_words(nar, s, r), min(r["voice_end"] + .5, r["end"]) + .07)]
        items = s.get("items") or []
        last = n == len(nar["scenes"]) - 1
        scenes.append(dict(id=s["id"], first=n == 0, dur=dur, style=s["overlay_style"], title=s["on_screen_title"], kicker=s.get("kicker"), chapter=s.get("chapter"), count=s.get("count"),
                           at=fr(s.get("overlay_at", .9)), delay=word_at(s, r) if s.get("overlay_word") else fr(s.get("overlay_at") or 0), items=items, itemsAt=[round(dur * (.12 + .5 * i / max(1, len(items)))) for i in range(len(items))],
                           cta=s.get("cta"), ctaAt=min(fr(r["voice_end"]) - a + 12, dur - 40), support=nar.get("support_note") if last else None, shots=shots, captions=caps, **{"from": a}))
    for f in pub.iterdir():
        if f.name not in keep:
            f.unlink()
    wj(case / "work/props.json", dict(brand=nar.get("brand", "DOSSIÊ"), total=scenes[-1]["from"] + scenes[-1]["dur"], scenes=scenes))
    src = rj(case / "research/sources.json")["sources"]
    (case / "out").mkdir(exist_ok=True)
    (case / "out/creditos.txt").write_text("\n".join(["Fontes:"] + [f"- {x['title']} ({x.get('publisher') or ''}) {x['url']}" for x in src] +
        (["", "Imagens:"] + [f"- {c}" for c in credits] if credits else []) + [""] + ([] if nar.get("human_voice") else ["Narração gerada por IA."]) + ["Imagens rotuladas ILUSTRATIVA não são registros do caso.", ""]), "utf-8")
    print(len(scenes), "cenas,", sum(len(s["shots"]) for s in scenes), "tomadas")


def browser():
    for f in [os.environ.get("REMOTION_BROWSER", "")] + sorted(glob.glob("/opt/pw-browsers/chromium_headless_shell-*/**/chrome-headless-shell", recursive=True)) + \
            sorted(glob.glob(str(Path.home() / ".cache/ms-playwright/chromium_headless_shell-*/**/*headless*shell"), recursive=True)):
        if f and os.access(f, os.X_OK) and Path(f).is_file():
            return f
    return None


def workspace():
    """Copia o esqueleto para o cache e instala uma vez."""
    d = Path(os.environ.get("DOSSIER_CACHE", Path.home() / ".cache/dossier")) / "remotion"
    d.mkdir(parents=True, exist_ok=True)
    pkg = d / "package.json"
    new = (SKILL / "assets/remotion/package.json").read_text()
    changed = not pkg.exists() or pkg.read_text() != new
    shutil.copytree(SKILL / "assets/remotion", d, dirs_exist_ok=True, ignore=shutil.ignore_patterns("node_modules"))
    if changed or not (d / "node_modules/remotion").exists():
        subprocess.run(["npm", "install", "--no-audit", "--no-fund"], cwd=d, check=True)
    return d


def node(case, *args):
    env = dict(os.environ)
    if browser():
        env["REMOTION_BROWSER"] = browser()
    subprocess.run(["node", str(workspace() / "render.mjs"), str(case), *map(str, args)], check=True, env=env)


def preview(case):
    """Um quadro de cada tomada, em tamanho real, antes do render completo."""
    p, d, a = rj(case / "work/props.json"), case / "work/preview", []
    shutil.rmtree(d, ignore_errors=True)
    d.mkdir(parents=True)
    for s in p["scenes"]:
        for i, x in enumerate(s["shots"]):
            a += [s["from"] + x["from"] + int(x["dur"] * .8), d / f"{s['id']}_{i}.jpg"]
    node(case, *a)
    grid(sorted(d.glob("*.jpg")), case / "work/preview.jpg")
    print("Previa: work/preview.jpg")


def sample(case):
    env = dict(os.environ, **({"REMOTION_BROWSER": browser()} if browser() else {}))
    r = subprocess.run(["node", str(workspace() / "render.mjs"), str(case), "--sample"], capture_output=True, text=True, env=env)
    m = re.search(r"SEGUNDOS_POR_QUADRO=([\d.]+)", r.stdout)
    return float(m[1]) if m else die("a amostra de render falhou:\n" + r.stderr[-1500:])


def grid(files, dst):
    from PIL import Image
    n = len(files)
    cols = min(5, n)
    g = Image.new("RGB", (cols * 370, -(-n // cols) * 650), "#222")
    for i, f in enumerate(files):
        im = Image.open(f).convert("RGB")
        im.thumbnail((360, 640))
        g.paste(im, (i % cols * 370 + 5, i // cols * 650 + 5))
    g.save(dst, quality=86)


def render(case):
    node(case)
    out = case / "out/final_9x16.mp4"
    fim = rj(case / "script/timing.json")["total"]  # som completa com silencio; -shortest comia o fim da imagem
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", str(case / "work/parts.txt"), "-i", str(case / "assets/mix.wav"),
                    "-map", "0:v", "-map", "1:a", "-c:v", "copy", "-af", f"apad=whole_dur={fim}", "-t", str(fim), "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-movflags", "+faststart", str(out)], check=True)
    print("Video: out/final_9x16.mp4")
