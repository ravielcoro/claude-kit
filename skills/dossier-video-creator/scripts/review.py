"""Revisao antes de gastar tempo: roteiro (antes da voz) e ensaio geral (antes do render)."""
import hashlib, subprocess
from datetime import datetime
from common import *
import script_tools as st

NOTES = {"gancho": "a primeira frase traz um fato concreto e estranho, que da para ver na cabeca",
         "clareza": "quem nunca ouviu falar do caso entende tudo de primeira",
         "tensao": "cada bloco abre uma pergunta que o seguinte responde; existe virada",
         "fatos": "cada afirmacao foi conferida na fonte e as versoes tem dono",
         "voz_alta": "lido em voz alta soa como gente falando, sem frase travada",
         "final": "fecha o caso com honestidade e deixa uma pergunta que da vontade de responder"}
CLICHE = re.compile(r"\bol[aá]\b|fala (galera|pessoal)|neste v[ií]deo|no v[ií]deo de hoje|voc[eê] n[aã]o vai acreditar|prepare-se|se inscrev|o que aconteceu a seguir|chocou o (brasil|mundo|pa[ií]s)|um dos casos mais|vale ressaltar|al[eé]m disso|em suma|mergulh", re.I)
TURN = re.compile(r"\b(mas|s[oó] que|por[eé]m|at[eé] que|at[eé] hoje|nunca|ningu[eé]m)\b", re.I)


class Report:
    def __init__(self):
        self.rows = []

    def add(self, area, name, ok, info, warn=False):
        self.rows.append(("OK" if ok else "ATENÇÃO" if warn else "REPROVADO", area, name, str(info)))

    @property
    def ok(self):
        return all(r[0] != "REPROVADO" for r in self.rows)

    def save(self, p, title, extra=()):
        md = [f"# {title}", "", f"Resultado: **{'APROVADO' if self.ok else 'REPROVADO'}**", "", "| Situação | Área | Item | Medida |", "|---|---|---|---|"]
        md += ["| " + " | ".join(x.replace("|", "/").replace("\n", " ") for x in r) + " |" for r in self.rows] + ["", *extra]
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text("\n".join(md) + "\n", "utf-8")
        for r in self.rows:
            if r[0] != "OK":
                print(" ".join(r[:1]), "|", " | ".join(r[1:]))
        print(f"{'APROVADO' if self.ok else 'REPROVADO'}: {sum(r[0] == 'OK' for r in self.rows)} de {len(self.rows)} itens ok. Relatorio: {p}")


# ---------- roteiro ----------
def script(case):
    nar, err, warn = st.validate(case)
    R = Report()
    R.add("Roteiro", "Fontes e formato", not err, "; ".join(err) or "ok")
    for w in warn:
        R.add("Roteiro", "Aviso", False, w, True)
    if err:
        return R
    sc = nar["scenes"]
    text = " ".join(s["voiceover_pt"] for s in sc)
    hook = sc[0]["voiceover_pt"]
    R.add("Gancho", "Tamanho", st.words(hook) <= 22, f"{st.words(hook)} palavras, limite 22")
    R.add("Gancho", "Fato concreto", bool(re.search(r"\d|\b[A-ZÀ-Ú][a-zà-ú]+", hook[1:])), "pede data, numero, nome ou lugar")
    c = CLICHE.findall(text)
    m = [x.group(0) for x in CLICHE.finditer(text)]
    R.add("Texto", "Sem frase pronta", not c, ", ".join(m) or "nenhuma")
    sent = [x for x in re.split(r"(?<=[.?!])\s+", text) if x.strip()]
    ln = [st.words(x) for x in sent]
    R.add("Texto", "Frase mais longa", max(ln) <= 28, f"{max(ln)} palavras: {sent[ln.index(max(ln))][:70]}")
    R.add("Texto", "Media por frase", 5 <= sum(ln) / len(ln) <= 16, f"{sum(ln) / len(ln):.1f} palavras (alvo 5 a 16)", True)
    first = [st.words(x) and re.findall(r"\w+", x)[0].lower() for x in sent]
    rep = [a for a, b, d in zip(first, first[1:], first[2:]) if a == b == d]
    R.add("Texto", "Comeco repetido", not rep, f"3 frases seguidas com '{rep[0]}'" if rep else "ok", True)
    R.add("Historia", "Virada", len(TURN.findall(text)) >= 2, f"{len(TURN.findall(text))} marca(s) de virada: mas, ate que, ninguem", len(sc) < 8)
    tail = " ".join(s["voiceover_pt"] + " " + (s["on_screen_title"] or "") for s in sc[-2:])
    R.add("Historia", "Pergunta no fim", "?" in tail, "a ultima parte precisa de uma pergunta")
    sty = [s["overlay_style"] for s in sc]
    run = max(sum(1 for _ in g) for k, g in __import__("itertools").groupby(sty) if k != "none") if set(sty) != {"none"} else 0
    R.add("Imagem", "Variedade de textos na tela", len(set(sty)) >= min(5, len(sc)) and run <= 3, f"{len(set(sty))} estilos, maior repeticao seguida {run}", True)
    use = [m for s in sc for m in aslist(s.get("media_ids"))]
    if use:
        top = max(set(use), key=use.count)
        R.add("Imagem", "Repeticao de midia", use.count(top) <= 3, f"{top} aparece em {use.count(top)} cenas; {len(set(use))} midias no total", True)
    real = [s for s in sc if s["overlay_style"] not in ("title_card", "cta")]
    if not nar.get("fiction") and any("origin" in s for s in sc):
        own = sum(s.get("origin") == "caso" for s in real)
        R.add("Imagem", "Imagens do proprio caso", own >= .9 * len(real), f"{own} de {len(real)} cenas pedem imagem do caso, minimo 90%. Sem material real suficiente, troque de caso ou peca ao usuario")
        # padrao pedido pelo usuario: recorte de jornal e video de verdade, foto generica so de apoio
        press = sum(s.get("media_type") in ("print", "doc") and s.get("origin") == "caso" for s in real)
        clips = sum(s.get("media_type") == "video" for s in real)
        R.add("Imagem", "Jornal, manchete e documento", press >= .4 * len(real), f"{press} de {len(real)} cenas com material do caso, minimo 40%")
        R.add("Imagem", "Video de verdade", clips >= .2 * len(real), f"{clips} de {len(real)} cenas, minimo 20%" + (f". Excecao: {nar['video_exception']}" if nar.get("video_exception") else ""), bool(nar.get("video_exception")))
    # leitura critica: programa nao julga historia, entao quem revisa assina com nota e motivo
    rv = rj(case / "script/review.json", {}) or {}
    fresh = rv.get("sha256") == st.sha(nar)
    for k, why in NOTES.items():
        n = (rv.get("notas") or {}).get(k) or {}
        ok = fresh and isinstance(n.get("nota"), (int, float)) and n["nota"] >= 8 and len(n.get("motivo") or "") >= 20
        R.add("Leitura crítica", k, ok, f"nota {n.get('nota')}: {n.get('motivo')}" if fresh and n else f"falta avaliar ({why})")
    return R


def template(case):
    """Cria a ficha de leitura critica. Notas ficam vazias ate alguem ler o roteiro."""
    nar = rj(case / "script/narration.json")
    old = rj(case / "script/review.json", {}) or {}
    if old.get("sha256") != st.sha(nar):
        wj(case / "script/review.json", dict(sha256=st.sha(nar), notas={k: dict(pergunta=v, nota=None, motivo="") for k, v in NOTES.items()}))
        print("Ficha nova: script/review.json. Leia o roteiro inteiro e preencha nota (0 a 10) e motivo.")


def script_gate(case):
    template(case)
    R = script(case)
    R.save(case / "out/revisao_roteiro.md", "Revisão do roteiro")
    return R.ok


# ---------- texto na tela ----------
def fonts():
    from PIL import ImageFont
    import video
    f = next((video.workspace() / "node_modules/@fontsource/special-elite/files").glob("special-elite-latin-400-normal.woff"))
    return lambda px: ImageFont.truetype(str(f), px)


def wrap(font, text, width, spacing=0):
    lines, cur = 1, ""
    for w in text.split():
        t = (cur + " " + w).strip()
        if cur and font.getlength(t) + spacing * len(t) > width:
            lines, cur = lines + 1, w
        else:
            cur = t
    return lines


def fit(t, big, w=846):
    return min(big, int(w / max(5, max(len(x) for x in t.split())) / .6))


def texts(R, pr):
    F = fonts()
    bad, worst = [], 0
    for s in pr["scenes"]:
        T, y = s.get("title"), s["style"]
        if y not in ("title_card", "cta", "name_card", "quote"):
            for c in s["captions"]:
                n = wrap(F(56), " ".join(w["t"] for w in c["words"]), 770)
                worst = max(worst, n)
                if n > 5:
                    bad.append(f"{s['id']}: legenda com {n} linhas")
        if not T or y == "none":
            continue
        big = dict(hook=150, date=126, counter=126, document=88, fact=92, list=66, title_card=140, quote=102, cta=117, name_card=82, stamp=170).get(y, 92)
        if y == "stamp":
            px = fit(T.replace(" ", "."), 170, 860)
            if px < 70:
                bad.append(f"{s['id']}: carimbo com {len(T)} letras fica pequeno ({px}px), use ate 20")
            continue
        wide = 900 if y in ("title_card", "quote") else 820 if y == "cta" else 846
        px = fit(T, big, wide)
        n = wrap(F(px), T, 940 if wide == 900 else 860 if y == "cta" else 842)
        if y in ("title_card", "quote", "cta"):
            lim = 5 if y == "quote" else 4
            if n > lim:
                bad.append(f"{s['id']}: titulo com {n} linhas, limite {lim}")
        elif y == "name_card":
            if n > 3:
                bad.append(f"{s['id']}: nome com {n} linhas")
        else:
            h = n * px * 1.06 + 90 + (56 if s.get("chapter") else 0) + len(s.get("items") or []) * 76
            if h > 416:
                bad.append(f"{s['id']}: texto do topo com {h:.0f}px, cabem 416 (encurte titulo ou itens)")
        for i in s.get("items") or []:
            if F(56).getlength("1. " + i) > 842:
                bad.append(f"{s['id']}: item longo demais: {i}")
        if s.get("kicker") and F(34).getlength(s["kicker"]) + 4 * len(s["kicker"]) > 842:
            bad.append(f"{s['id']}: kicker longo demais")
    R.add("Texto na tela", "Cabe sem cortar", not bad, "; ".join(bad) or f"legenda mais alta com {worst} linhas")


# ---------- midia ----------
def media(R, case, nar, pr):
    from PIL import Image, ImageStat
    man = {x["id"]: x for x in rj(case / "research/media_manifest.json", {"items": []})["items"]}
    need = {s["id"]: s["dur"] / FPS for s in pr["scenes"]}
    bad, soft, fake = [], [], []
    for s in nar["scenes"]:
        for m in aslist(s.get("media_ids")):
            x = man[m]
            mine = x.get("relation") == "caso" and x.get("relation_proof")
            if s.get("origin") == "caso" and not mine:
                fake.append(f"{s['id']}: {m} nao foi confirmada como imagem do caso (fetch_archive.py relate)")
            if not mine and s["overlay_style"] not in ("title_card", "cta") and not (x.get("label") or "").upper().startswith("IMAGEM ILUSTRATIVA"):
                fake.append(f"{s['id']}: {m} e referencia e precisa do selo IMAGEM ILUSTRATIVA")
            f = case / x["local_file"]
            if hashlib.sha256(f.read_bytes()).hexdigest() != x["sha256"] and x["width"] <= 3000 and x["height"] <= 3000 and f.suffix != ".jpg":
                bad.append(f"{m}: arquivo mudou depois de aprovado")
            if x.get("kind") == "video":
                e = subprocess.run(["ffmpeg", "-v", "error", "-xerror", "-i", str(f), "-map", "0:v:0", "-f", "null", "-"], capture_output=True, text=True)
                if e.returncode:
                    bad.append(f"{m}: video com defeito")
                left = x["duration"] - float((s.get("clip_start") or {}).get(m, 0))
                if left < need[s["id"]]:
                    soft.append(f"{s['id']}: {m} tem {left:.1f}s para cena de {need[s['id']]:.1f}s, vai repetir")
            if (x["width"] < 900 if x.get("marks") else min(x["width"], x["height"]) < 360):  # recorte de jornal ocupa a largura da tela
                bad.append(f"{m}: {x['width']}x{x['height']}, resolucao baixa demais")
            elif x["width"] < 800:
                soft.append(f"{m}: {x['width']}px de largura, pode ficar borrado")
            lum = ImageStat.Stat(Image.open(case / (x.get("thumb") or x["local_file"])).convert("L")).mean[0]
            if lum < 14:
                soft.append(f"{m}: imagem quase preta")
    if not nar.get("fiction"):
        kind = {s["id"]: [man[m] for m in aslist(s.get("media_ids"))] for s in nar["scenes"]}
        lack = [s["id"] for s in nar["scenes"] if s.get("media_type") == "video" and not any(x.get("kind") == "video" for x in kind[s["id"]])]
        R.add("Imagens", "Cena de video tem video", not lack, "sem arquivo de video: " + ", ".join(lack) if lack else "ok")
        stock = {x["id"] for v in kind.values() for x in v if x.get("provider") == "openimages"}
        R.add("Imagens", "Foto de banco generico", len(stock) <= 1, f"{len(stock)} no video, maximo 1")
    R.add("Imagens", "Nada aleatorio passando por real", not fake, "; ".join(dict.fromkeys(fake)) or "ok")
    R.add("Imagens", "Arquivos integros", not bad, "; ".join(dict.fromkeys(bad)) or "todos abrem")
    R.add("Imagens", "Qualidade", not soft, "; ".join(dict.fromkeys(soft)) or "ok", True)


# ---------- voz e som ----------
def sound(R, case, tm):
    import numpy as np
    import qa, voice
    vt, mix = case / "assets/voice_track.wav", case / "assets/mix.wav"
    if not (vt.exists() and mix.exists()):
        return R.add("Som", "Arquivos", False, "rode voice e audio")
    low = [f"{r['id']} {r['match']:.0%}" for r in tm["scenes"] if r["match"] < .85]
    R.add("Voz", "Diz o que esta escrito", not low, ", ".join(low) or "todas as cenas acima de 85%")
    n = sum(len(r["words"]) for r in tm["scenes"])
    talk = sum(r["voice_end"] - r["voice_start"] for r in tm["scenes"])
    R.add("Voz", "Ritmo", 115 <= n / talk * 60 <= 185, f"{n / talk * 60:.0f} palavras por minuto falado")
    order = [w["at"] for r in tm["scenes"] for w in r["words"]]
    hole = max((b - a for a, b in zip(order, order[1:])), default=0)
    R.add("Voz", "Buraco na fala", hole <= 2.8, f"maior intervalo entre palavras {hole:.1f}s", True)
    R.add("Voz", "Tempos em ordem", all(a <= b for a, b in zip(order, order[1:])), "legenda segue a fala")
    x = voice.pcm(vt)
    R.add("Voz", "Sem estourar", (np.abs(x) > .995).mean() < 1e-4, f"pico {np.abs(x).max():.2f}")
    R.add("Som", "Duracao", abs(len(voice.pcm(mix)) / 16000 - tm["total"]) < .15, f"{len(voice.pcm(mix)) / 16000:.1f}s para {tm['total']:.1f}s")
    L, P = qa.lufs(mix), qa.peak(mix)
    R.add("Som", "Volume", L is not None and -16 <= L <= -12.5, f"{L} LUFS")
    R.add("Som", "Pico", P is not None and P <= -.5, f"{P} dBTP")


# ---------- quadros ----------
def frames(R, case, pr):
    import numpy as np
    from PIL import Image
    d, dark, same, prev = case / "work/preview", [], [], None
    for s in pr["scenes"]:
        for i, x in enumerate(s["shots"]):
            a = np.asarray(Image.open(d / f"{s['id']}_{i}.jpg").convert("L").resize((108, 192)), float)
            zone = a[60:132] if x["layout"] in ("band", "polaroid", "print") else a
            if x["layout"] != "blur" and np.percentile(zone, 90) < 22:
                dark.append(f"{s['id']}_{i}")
            key = (x["src"], x.get("zoom"))
            if prev and prev[0] == key and x["kind"] != "video" and x["layout"] == prev[1]:
                same.append(f"{s['id']}_{i}")
            prev = (key, x["layout"])
    R.add("Quadros", "Escuro demais", not dark, ", ".join(dark) or "nenhum")
    R.add("Quadros", "Mesma foto em cortes seguidos", len(same) <= len(pr["scenes"]) * .25, ", ".join(same) or "nenhuma", True)


def digest(case):
    """Impressao digital de tudo o que entra no video: mudou algo, a revisao cai."""
    h = hashlib.sha256((case / "work/props.json").read_bytes())
    for f in sorted((case / "work/public").iterdir()) + [case / "assets/mix.wav"] + sorted((SKILL / "assets/remotion/src").iterdir()):
        h.update(f.name.encode() + (hashlib.sha256(f.read_bytes()).digest() if f.exists() else b"-"))
    return h.hexdigest()


def preflight(case):
    import video
    nar, tm, pr = rj(case / "script/narration.json"), rj(case / "script/timing.json"), rj(case / "work/props.json")
    R = script(case)
    none = [s["id"] for s in nar["scenes"] if not aslist(s.get("media_ids"))]
    R.add("Imagens", "Toda cena com foto ou video real", not none, ", ".join(none) or "ok")
    draft = ((rj(case / "assets/voice_selected.json") or {}).get("selected") or {}).get("provider") == "rascunho"
    R.add("Voz", "Voz definitiva", not draft, "voz de rascunho: serve para ensaio, nao para publicar" if draft else "ok", True)
    texts(R, pr)
    media(R, case, nar, pr)
    sound(R, case, tm)
    extra = []
    if R.ok:  # so gasta tempo com quadros se o basico passou
        video.preview(case)
        frames(R, case, pr)
        if R.ok:
            sec = video.sample(case)
            left = pr["total"] * sec
            R.add("Render", "Amostra de 1 segundo", True, f"{sec:.2f}s por quadro; video inteiro em cerca de {left / 60:.0f} min")
            extra = ["Falta olhar `work/preview.jpg` inteira. Se estiver boa: `dossier.py approve-look`."]
    wj(case / "work/preflight.json", dict(ok=R.ok, digest=digest(case), look=None, at=datetime.now().isoformat(timespec="seconds")))
    R.save(case / "out/revisao_geral.md", "Ensaio geral antes do render", extra)
    print("\n".join(extra))
    return R.ok


def approve_look(case):
    p = rj(case / "work/preflight.json") or die("rode preflight antes")
    if not p["ok"] or p["digest"] != digest(case):
        die("o ensaio reprovou ou algo mudou depois dele: rode preflight de novo")
    p["look"] = datetime.now().isoformat(timespec="seconds")
    wj(case / "work/preflight.json", p)
    print("Visual aprovado. Pode renderizar")


def render_gate(case, test=False):
    p = rj(case / "work/preflight.json") or {}
    if not p.get("ok"):
        die("render bloqueado: rode preflight e corrija o que reprovar")
    if p["digest"] != digest(case):
        die("render bloqueado: algo mudou depois do ensaio. Rode preflight de novo")
    if not test and ((rj(case / "assets/voice_selected.json") or {}).get("selected") or {}).get("provider") == "rascunho":
        die("render bloqueado: a voz ainda e a de rascunho. Gere a definitiva, ou use --test para um render de teste")
    if not p.get("look"):
        die("render bloqueado: olhe work/preview.jpg e rode approve-look")
