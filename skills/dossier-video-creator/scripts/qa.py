"""Confere o video pronto e escreve out/qa_report.md. Sai com erro se algo reprovar."""
import subprocess, tempfile
import numpy as np
from common import *
import script_tools, video, voice


def ff(*a):
    r = subprocess.run(["ffmpeg", "-hide_banner", "-nostats", *map(str, a)], capture_output=True, text=True)
    return r.stderr


def lufs(f):
    m = re.findall(r"I:\s+(-?[\d.]+) LUFS", ff("-i", f, "-af", "ebur128=peak=true", "-f", "null", "-"))
    return float(m[-1]) if m else None


def peak(f):
    m = re.findall(r"Peak:\s+(-?[\d.]+) dBFS", ff("-i", f, "-af", "ebur128=peak=true", "-f", "null", "-"))
    return float(m[-1]) if m else None


def lum(c):
    c = np.asarray(c, float) / 255
    c = np.where(c <= .03928, c / 12.92, ((c + .055) / 1.055) ** 2.4)
    return c @ [.2126, .7152, .0722]


def run(case):
    from PIL import Image
    f = case / "out/final_9x16.mp4"
    nar, tm, pr = rj(case / "script/narration.json"), rj(case / "script/timing.json"), rj(case / "work/props.json")
    rows = []
    def ck(name, ok, info, warn=False):
        rows.append(("OK" if ok else "ATENÇÃO" if warn else "REPROVADO", name, info))
    p = json.loads(subprocess.check_output(["ffprobe", "-v", "error", "-show_streams", "-show_format", "-of", "json", str(f)]))
    v = next(s for s in p["streams"] if s["codec_type"] == "video")
    a = next((s for s in p["streams"] if s["codec_type"] == "audio"), None)
    ck("Formato", (v["width"], v["height"], v["codec_name"], a and a["codec_name"], v["pix_fmt"]) == (W, H, "h264", "aac", "yuv420p"),
       f"{v['width']}x{v['height']}, {v['codec_name']}, {a and a['codec_name']}, {v['r_frame_rate']} qps")
    dv, da = float(v["duration"]), float(a["duration"]) if a else 0
    ck("Duração do vídeo e do áudio", abs(dv - da) < .12, f"vídeo {dv:.2f}s, áudio {da:.2f}s")
    tgt = nar.get("target_duration_s")
    if tgt:
        ck("Duração alvo", abs(dv - tgt) <= tgt * .15, f"{dv:.1f}s para alvo de {tgt}s", True)
    # sincronia: ouve de novo o arquivo final e compara com o tempo das legendas
    heard = voice.transcribe(f)
    caps = [(w["t"], (s["from"] + w["at"]) / FPS) for s in pr["scenes"] for c in s["captions"] for w in c["words"]]
    import difflib
    A, Bb = [voice.norm(t) for t, _ in caps], [voice.norm(h[0]) for h in heard]
    sm = difflib.SequenceMatcher(None, A, Bb, autojunk=False)
    dif = [caps[i + k][1] - heard[j + k][1] for i, j, n in sm.get_matching_blocks() for k in range(n)]
    ck("Fala igual ao roteiro", sm.ratio() > .85, f"{sm.ratio():.0%} das palavras reconhecidas na mixagem final")
    if dif:
        q = np.percentile(np.abs(dif), 90)
        ck("Sincronia legenda e voz", q < .35, f"desvio mediano {np.median(dif) * 1000:+.0f} ms, 90% abaixo de {q * 1000:.0f} ms")
    # cortes
    plan = [(s["from"] + x["from"]) / FPS for s in pr["scenes"] for x in s["shots"]][1:]
    longest = max(x["dur"] for s in pr["scenes"] for x in s["shots"]) / FPS
    ck("Ritmo de cortes", longest <= 5.2, f"{len(plan)} cortes, tomada mais longa {longest:.1f}s", True)
    black = [m for m in re.findall(r"black_start:([\d.]+) black_end:([\d.]+)", ff("-i", f, "-vf", "blackdetect=d=0.25:pix_th=0.04", "-an", "-f", "null", "-")) if float(m[0]) > .1 and float(m[1]) < dv - .1]
    ck("Tela preta no meio", not black, f"{len(black)} trecho(s)")
    froz = re.findall(r"freeze_start: ([\d.]+)", ff("-i", f, "-vf", "scale=270:-2,freezedetect=n=0.0003:d=1.5", "-an", "-f", "null", "-"))
    ck("Imagem congelada", not froz, f"{len(froz)} trecho(s)")
    # audio
    L, P = lufs(f), peak(f)
    ck("Volume geral", L is not None and -16 <= L <= -12.5, f"{L} LUFS")
    ck("Pico sem estourar", P is not None and P <= -.5, f"{P} dBTP")
    vo, am = voice.pcm(case / "assets/voice_track.wav"), voice.pcm(case / "assets/ambience_ducked.wav")
    raw = voice.pcm(case / "assets/ambience.wav")
    n = min(len(vo), len(am), len(raw)) // 1600
    e = lambda x: np.sqrt((x[:n * 1600].reshape(n, 1600) ** 2).mean(1)) + 1e-7
    ev, ea, er = e(vo), e(am), e(raw)
    talk = ev > ev.max() * .08
    gain = 20 * np.log10(ea / er)
    margin = -16 - lufs_part(case / "assets/ambience_ducked.wav", talk)
    ck("Voz acima da trilha", margin >= 12, f"trilha {margin:.0f} dB abaixo da voz durante a fala")
    if (~talk).sum() > 3:
        ck("Ducking", np.median(gain[~talk]) - np.median(gain[talk]) > 1, f"trilha desce {np.median(gain[~talk]) - np.median(gain[talk]):.1f} dB quando a voz entra", True)
    # legibilidade
    cps = [(s["id"], sum(len(w["t"]) + 1 for w in c["words"]) / max(.1, (c["to"] - c["from"]) / FPS)) for s in pr["scenes"] for c in s["captions"]]
    worst = max(cps, key=lambda x: x[1])
    ck("Velocidade das legendas", worst[1] <= 23, f"máximo de {worst[1]:.0f} letras por segundo ({worst[0]})", True)
    px = int(re.search(r"CAPTION_PX = (\d+)", (SKILL / "assets/remotion/src/theme.js").read_text("utf-8"))[1])
    ck("Tamanho da letra", px >= 48, f"legenda em {px} px, equivale a uns {px * 390 / W:.0f} px num celular de 390 px de largura")
    mb = f.stat().st_size / 1e6
    ck("Tamanho do arquivo", mb <= 250, f"{mb:.0f} MB", True)
    con, shots = [], []
    with tempfile.TemporaryDirectory() as d:
        for s in pr["scenes"]:
            c = s["captions"][len(s["captions"]) // 2]
            t = (s["from"] + (c["from"] + c["to"]) / 2) / FPS
            g = Path(d) / f"{s["id"]}.png"
            ff("-y", "-ss", t, "-i", f, "-frames:v", 1, g)
            shots.append(g)
            if s["style"] in ("title_card", "cta", "name_card", "quote"):
                continue  # sem caixa de legenda nesses estilos
            px = np.asarray(Image.open(g).convert("RGB"))[1396:1410, 100:900].reshape(-1, 3)
            con.append((float((lum([242, 234, 219]) + .05) / (np.percentile(lum(px), 95) + .05)), s["id"]))
        video.grid(shots, case / "out/qa_frames.jpg")
    ck("Contraste da legenda", not con or min(con)[0] >= 4.5, f"pior caso {min(con)[0]:.1f}:1 ({min(con)[1]})" if con else "nenhuma cena com legenda")
    # conteudo e direitos
    _, err, warn = script_tools.validate(case)
    ck("Roteiro e fontes", not err, "; ".join(err) or "cada cena aponta para fonte registrada")
    man = {x["id"]: x for x in rj(case / "research/media_manifest.json", {"items": []})["items"]}
    use = [m for s in nar["scenes"] for m in aslist(s.get("media_ids"))]
    bad = [m for m in use if not man.get(m, {}).get("usable_in_render")]
    ck("Direitos das imagens", not bad, f"{len(set(use))} imagem(ns) de acervo, {len(bad)} sem liberação")
    st = "REPROVADO" if any(r[0] == "REPROVADO" for r in rows) else "APROVADO COM ATENÇÕES" if any(r[0] != "OK" for r in rows) or warn else "APROVADO"
    md = [f"# Relatório de qualidade: {nar['title']}", "", f"Resultado: **{st}**", "", "| Situação | Item | Medida |", "|---|---|---|"] + [f"| {a} | {b} | {c} |" for a, b, c in rows]
    if warn:
        md += ["", "## Avisos do roteiro", ""] + [f"- {w}" for w in warn]
    md += ["", "## Falta olho e ouvido humano", "", "- Ver `out/qa_frames.jpg` e ouvir o vídeo inteiro uma vez.", "- Conferir se cada imagem de acervo mostra o que o rótulo diz.", "- Marcar o conteúdo como gerado por IA ao publicar.", ""]
    (case / "out/qa_report.md").write_text("\n".join(md), "utf-8")
    print("\n".join(md))
    return st != "REPROVADO"


def lufs_part(f, talk):
    """Nivel medio da trilha so nos trechos com fala, em escala parecida com LUFS."""
    base = lufs(f)
    x = voice.pcm(f)
    n = min(len(talk), len(x) // 1600)
    e = (x[:n * 1600].reshape(n, 1600) ** 2).mean(1)
    return base + 10 * np.log10(e[talk[:n]].mean() / e.mean())
