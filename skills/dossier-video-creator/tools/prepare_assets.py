#!/usr/bin/env python3
"""roteiro.json -> arquivos do motor, midia organizada, timeline.json e legendas .srt/.ass.

  prepare_assets.py roteiro --case assets/<caso>            valida e converte o roteiro
  prepare_assets.py midia   --case assets/<caso>            organiza o que estiver em midia/
  prepare_assets.py buscar  --case assets/<caso> [--cena s03]  procura foto livre para cenas sem midia
  prepare_assets.py timeline --case assets/<caso>           grava timeline.json, .srt e .ass
"""
import argparse, hashlib, importlib.util, subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "scripts"))
from common import *
import script_tools as st

FETCH = SKILL.parent / "press-archive-research/scripts/fetch_archive.py"
MOOD = dict(gancho="suspense", contexto="suspense", virada="tensao", conclusao_oficial="tensao", pontas_soltas="drama", pergunta_final="drama")
STYLE = dict(nenhum="none", gancho="hook", titulo="title_card", data="date", fato="fact", lista="list", citacao="quote", carimbo="stamp",
             documento="document", ficha="name_card", contador="counter", final="cta")
STATUS = dict(fato_confirmado="fact", alegacao_nao_concluida="disputed", texto_editorial="editorial")
RIGHTS = ("user_provided", "public_domain_or_cc", "official_doc_review", "editorial_reference_only")  # as duas ultimas so entram depois de fetch_archive.py approve


def load(case):
    import jsonschema
    r = rj(case / "roteiro.json") or die(f"falta {case / 'roteiro.json'}")
    v = jsonschema.Draft202012Validator(rj(SKILL / "schema/roteiro.schema.json"))
    err = [f"{'/'.join(map(str, e.path)) or 'raiz'}: {e.message[:160]}" for e in sorted(v.iter_errors(r), key=lambda e: list(map(str, e.path)))]
    if err:
        die("roteiro.json fora do formato:\n  - " + "\n  - ".join(err[:20]))
    c, ids = r["cenas"], [x["id"] for x in r["cenas"]]
    if len(set(ids)) != len(ids):
        err.append("id de cena repetido")
    if [i for a in r["atos"] for i in a["cenas"]] != ids:
        err.append("atos precisam listar todas as cenas, na mesma ordem, uma vez cada")
    prev = 0
    for x in c:
        if abs(x["inicio_s"] - prev) > .15 or x["fim_s"] <= x["inicio_s"]:
            err.append(f"{x['id']}: tempo fora de ordem")
        prev = x["fim_s"]
    src = {f["id"] for f in r["fontes"]}
    facts = {f["id"]: f for f in r["fatos"]}
    if set(src) & set(facts):
        err.append("fonte e fato nao podem ter o mesmo id")
    for f in r["fatos"]:
        if f["status"] == "alegacao_nao_concluida" and not f.get("de_quem"):
            err.append(f"fato {f['id']}: alegacao sem dono (de_quem)")
        err += [f"fato {f['id']}: fonte {x} nao existe" for x in f["fontes"] if x not in src]
    if not r["cenas"][0]["fala"].startswith(r["hook"]["texto"][:20]):
        err.append("a primeira cena precisa abrir com hook.texto")
    n = sum(st.words(x["fala"]) for x in c)
    if abs(n - r["narracao"]["palavras"]) > 3:
        err.append(f"narracao.palavras diz {r['narracao']['palavras']}, a fala tem {n}")
    if abs(n / prev * 60 - r["narracao"]["wpm"]) > 8:
        err.append(f"narracao.wpm diz {r['narracao']['wpm']}, os tempos dao {n / prev * 60:.0f}")
    if err:
        die("roteiro.json com problema:\n  - " + "\n  - ".join(err))
    return r


def convert(case):
    """Gera script/narration.json e research/sources.json, o formato interno do motor."""
    r = load(case)
    for d in ("research", "script", "assets/sfx", "assets/voice", "out", "work", "midia"):
        (case / d).mkdir(parents=True, exist_ok=True)
    old = {s["id"]: s for s in (rj(case / "script/narration.json") or {"scenes": []})["scenes"]}
    man = (rj(case / "research/media_manifest.json") or {"items": []})["items"]
    mood = {i: a.get("clima") or MOOD[a["nome"]] for a in r["atos"] for i in a["cenas"]}
    sc = []
    # ordem das imagens na cena = ordem dos nomes em midia/ (s10_0_, s10_1_)
    pos = {hashlib.sha256(p.read_bytes()).hexdigest() + p.stem.split("_")[0]: i for i, p in enumerate(sorted(p for p in (case / "midia").iterdir() if p.is_file()))}
    for x in r["cenas"]:
        k = x["overlay_card"]
        ids = [m["id"] for m in sorted(man, key=lambda m: pos.get(m["sha256"] + x["id"], 9999)) if x["id"] in m["scene_ids"] and m["usable_in_render"]]
        s = dict(id=x["id"], start_s=x["inicio_s"], end_s=x["fim_s"], voiceover_pt=x["fala"], on_screen_title=k.get("titulo", ""), visual_query=x["query_ou_prompt_midia"],
                 overlay_style=STYLE[k["tipo"]], source_refs=x["fontes"], claim_status=STATUS[x["status_factual"]], media_ids=ids, move=x["movimento_camera"],
                 sfx=x["sfx_sugerido"], caption=x["legenda_curta"], label=x["selo_topo"], origin=x["origem_imagem"], media_type=x["tipo_midia"], mood=mood[x["id"]])
        opt = dict(kicker=k.get("sobretitulo"), items=k.get("itens"), overlay_at=k.get("entra_em_s"), overlay_word=k.get("entra_na_palavra"), cta=k.get("botao"), chapter=x.get("capitulo"), layout=x.get("layout"),
                   transition=x.get("transicao"), tts_text=x.get("fala_tts"), hold_s=x.get("pausa_s"), photo_caption=x.get("legenda_foto"),
                   count={"from": k["contagem"]["de"], "to": k["contagem"]["ate"]} if k.get("contagem") else None,
                   focus={i: x["foco"] for i in ids} if x.get("foco") else None, clip_start=old.get(x["id"], {}).get("clip_start"),
                   position=old.get(x["id"], {}).get("position"), tts_seed=old.get(x["id"], {}).get("tts_seed"))
        sc.append({**s, **{a: b for a, b in opt.items() if b not in (None, [], "")}})
    if (case / "script/timing.json").exists():  # mantem os tempos reais da voz enquanto a fala for a mesma
        tm = {t["id"]: t for t in rj(case / "script/timing.json")["scenes"]}
        if [s["id"] for s in sc] == list(tm) and all([w["t"] for w in tm[s["id"]]["words"]] == s["voiceover_pt"].split() for s in sc):
            for s in sc:
                s["start_s"], s["end_s"] = round(tm[s["id"]]["start"], 2), round(tm[s["id"]]["end"], 2)
    wj(case / "script/narration.json", dict(title=r["caso"], slug=r["slug"], brand=r["marca"], target_duration_s=r["duracao_alvo_s"], open_question=r["em_aberto"],
                                             support_note=r.get("aviso_apoio", ""), caption_mode=r.get("legenda_modo", "fala"), human_voice=r.get("voz_humana", False), video_exception=r.get("excecao_video"), fiction=r["ficcao"], scenes=sc))
    kind = dict(fato_confirmado="confirmed", alegacao_nao_concluida="disputed")
    wj(case / "research/sources.json", dict(case=r["slug"], sources=[dict(id=f["id"], title=f["titulo"], publisher=f.get("editor"), url=f["url"], opened=f["lida"]) for f in r["fontes"]],
                                             facts=[dict(id=f["id"], claim=f["afirmacao"], status=kind[f["status"]], source_refs=f["fontes"], note=f.get("de_quem"), quote_verified=f.get("citacao_conferida", False)) for f in r["fatos"]]))
    return r


def archive():
    spec = importlib.util.spec_from_file_location("fetch_archive", FETCH)
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


def media(case):
    """Importa midia/<cena>_qualquer-nome.ext. A origem e os direitos ficam em midia/direitos.json."""
    r = convert(case)
    f = case / "midia/direitos.json"
    rights, ids, new = rj(f) or {}, {x["id"]: x for x in r["cenas"]}, 0
    mod = archive()
    man = (rj(case / "research/media_manifest.json") or {"items": []})["items"]
    have = {x["sha256"] for x in man}
    for p in sorted((case / "midia").iterdir()):
        if p.suffix.lower() not in mod.IMG + mod.VID:
            continue
        sid = next((i for i in sorted(ids, key=len, reverse=True) if p.stem == i or p.stem.startswith(i + "_")), None)
        if not sid:
            print(f"aviso: {p.name} nao comeca com o id de uma cena (ex.: s03_rua.jpg)")
            continue
        d = rights.setdefault(p.name, dict(direitos="", origem="", relacao="", prova="", autor="", licenca="", url=""))
        if d["direitos"] not in RIGHTS or not d["origem"]:
            print(f"pendente: {p.name}: preencha direitos ({' ou '.join(RIGHTS)}) e origem em midia/direitos.json")
            continue
        sha = hashlib.sha256(p.read_bytes()).hexdigest()
        if sha in have:  # mesma imagem em outra cena: so registra a cena
            m = rj(case / "research/media_manifest.json")
            x = next(x for x in m["items"] if x["sha256"] == sha)
            if sid not in x["scene_ids"]:
                x["scene_ids"].append(sid)
                wj(case / "research/media_manifest.json", m)
            continue
        have.add(sha)
        cmd = [sys.executable, str(FETCH), "import", "--case", str(case), "--scene", sid, "--file", str(p), "--rights", d["direitos"], "--title", d["origem"]]
        for a, b in (("--author", "autor"), ("--license", "licenca"), ("--source-url", "url")):
            cmd += [a, d[b]] if d.get(b) else []
        marks = p.with_suffix(".json")
        subprocess.run(cmd + (["--marks", str(marks)] if marks.exists() else []), check=True)
        if d.get("relacao") == "caso":
            i = rj(case / "research/media_manifest.json")["items"][-1]["id"]
            subprocess.run([sys.executable, str(FETCH), "relate", "--case", str(case), "--ids", i, "--type", "caso", "--proof", d.get("prova", "")], check=True)
        new += 1
    wj(f, rights)
    # rotulo de cada imagem = "selo" em direitos.json, senao o selo_topo da cena
    selo = {hashlib.sha256((case / "midia" / k).read_bytes()).hexdigest(): v["selo"] for k, v in rights.items() if v.get("selo") and (case / "midia" / k).exists()}
    mf = case / "research/media_manifest.json"
    if mf.exists():
        m = rj(mf)
        for x in m["items"]:
            if x["scene_ids"] and x["scene_ids"][0] in ids and not x.get("label"):
                x["label"] = selo.get(x["sha256"]) or ids[x["scene_ids"][0]]["selo_topo"]
        wj(mf, m)
    convert(case)
    miss = missing(case)
    print(f"{new} midia(s) nova(s). Cenas sem midia real: {', '.join(miss) or 'nenhuma'}")
    return miss


def missing(case):
    return [s["id"] for s in rj(case / "script/narration.json")["scenes"] if not aslist(s.get("media_ids"))]


def search(case, only):
    origin = {x["id"]: x["origem_imagem"] for x in convert(case)["cenas"]}
    for i in [only] if only else missing(case):
        # cena que pede imagem do caso nunca busca em banco generico
        prov = "wikimedia,internet_archive,europeana,brave" + (",openimages" if origin[i] == "referencia" else "")
        subprocess.run([sys.executable, str(FETCH), "search", "--case", str(case), "--scene", i, "--max", "3", "--providers", prov], check=True)
    media(case)
    print("Olhe research/contact_sheet.html e descarte o que nao combina antes de seguir.")


def stamp(s, ass=False):
    ms = round(s * 1000)
    h, m, x, k = ms // 3600000, ms // 60000 % 60, ms // 1000 % 60, ms % 1000
    return f"{h}:{m:02d}:{x:02d}.{k // 10:02d}" if ass else f"{h:02d}:{m:02d}:{x:02d},{k:03d}"


def timeline(case):
    """Com voz: tempo real de cada palavra. Sem voz: estimativa pelo roteiro."""
    import video
    nar, tm = rj(case / "script/narration.json") or die("rode roteiro antes"), rj(case / "script/timing.json")
    real = bool(tm) and [t["id"] for t in tm["scenes"]] == [s["id"] for s in nar["scenes"]] and \
        all([w["t"] for w in t["words"]] == s["voiceover_pt"].split() for t, s in zip(tm["scenes"], nar["scenes"]))
    man = {x["id"]: x for x in (rj(case / "research/media_manifest.json") or {"items": []})["items"]}
    rows, caps = [], []
    for n, s in enumerate(nar["scenes"]):
        if real:
            t = tm["scenes"][n]
        else:
            ws, a, b = s["voiceover_pt"].split(), s["start_s"], s["end_s"]
            tot, acc, w = sum(len(x) + 1 for x in ws), 0, []
            for x in ws:
                w.append(dict(t=x, at=round(a + (b - a - .3) * acc / tot, 3)))
                acc += len(x) + 1
            t = dict(start=a, end=b, voice_start=a, voice_end=b - .3, words=w)
        cs = [dict(inicio_s=round(c["a"], 2), fim_s=round(c["b"], 2), texto=" ".join(w["t"] for w in c["words"])) for c in video.split_caps(video.cap_words(nar, s, t), min(t["voice_end"] + .5, t["end"]))]
        caps += cs
        rows.append(dict(id=s["id"], inicio_s=round(t["start"], 3), fim_s=round(t["end"], 3), selo=s.get("label"), cartao=s["overlay_style"], movimento=s.get("move"),
                         midia=[man[m]["local_file"] for m in aslist(s.get("media_ids")) if m in man], legendas=cs))
    wj(case / "timeline.json", dict(fps=FPS, largura=W, altura=H, tempos="voz real" if real else "estimativa", total_s=rows[-1]["fim_s"], cenas=rows))
    (case / "out").mkdir(exist_ok=True)
    (case / "out/legendas.srt").write_text("\n".join(f"{i}\n{stamp(c['inicio_s'])} --> {stamp(c['fim_s'])}\n{c['texto']}\n" for i, c in enumerate(caps, 1)), "utf-8")
    head = ("[Script Info]\nScriptType: v4.00+\nPlayResX: 1080\nPlayResY: 1920\n\n[V4+ Styles]\nFormat: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, "
            "Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding\n"
            "Style: Dossie,Special Elite,56,&H00DFECF3,&H00DFECF3,&H26070708,&H26070708,0,0,0,0,100,100,0,0,3,14,0,7,131,151,1420,1\n\n[Events]\nFormat: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text\n")
    (case / "out/legendas.ass").write_text(head + "".join(f"Dialogue: 0,{stamp(c['inicio_s'], 1)},{stamp(c['fim_s'], 1)},Dossie,,0,0,0,,{c['texto']}\n" for c in caps), "utf-8")
    print(f"timeline.json: {len(rows)} cenas, {rows[-1]['fim_s']:.1f}s ({'voz real' if real else 'estimativa'}); {len(caps)} legendas em .srt e .ass")


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("cmd", choices=["roteiro", "midia", "buscar", "timeline"])
    p.add_argument("--case", required=True)
    p.add_argument("--cena")
    a = p.parse_args()
    c = Path(a.case).resolve()
    if a.cmd == "roteiro":
        r = convert(c)
        print(f"roteiro.json valido: {len(r['cenas'])} cenas, {r['narracao']['palavras']} palavras")
    elif a.cmd == "midia":
        media(c)
    elif a.cmd == "buscar":
        search(c, a.cena)
    else:
        timeline(c)
