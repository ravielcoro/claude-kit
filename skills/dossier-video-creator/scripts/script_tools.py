"""Valida o roteiro, gera script_draft.md e controla a aprovacao."""
import hashlib, json, re
from datetime import datetime
from common import *

STYLES = {"hook", "title_card", "date", "fact", "list", "quote", "stamp", "document", "none", "cta", "name_card", "counter"}
MOVES = {"aproximar", "recuar", "deslizar", "fechar", "parado"}
SFX = {"corte", "impacto", "papel", "tecla", "tensao"}
LAYOUTS = {"band", "full", "blur", "polaroid", "print"}
REQ = ("id", "start_s", "end_s", "voiceover_pt", "on_screen_title", "visual_query", "overlay_style", "source_refs")
HEDGE = re.compile(r"segundo|conforme|de acordo|aleg|vers[aã]o|teria|disse|afirm|sustent|hip[oó]tese|suspeit|talvez|n[aã]o se sabe|sem confirma", re.I)
SUPPORT = [(re.compile(r"suic[ií]d|tirou a pr[oó]pria vida", re.I), "188", "Precisa conversar? CVV: ligue 188"),
           (re.compile(r"feminic|esposa|namorada|companheira|viol[eê]ncia (dom[eé]stica|contra a mulher)|estupr", re.I), "180", "Violência contra a mulher: ligue 180. Emergência: 190"),
           (re.compile(r"crian[cç]a|menin[oa]|adolescente|abuso sexual", re.I), "100", "Violência contra criança: disque 100")]


def words(t):
    return len(re.findall(r"\w+", t or ""))


def sha(nar):
    return hashlib.sha256("\n".join(s["voiceover_pt"].strip() for s in nar["scenes"]).encode()).hexdigest()


def validate(case):
    nar = rj(case / "script/narration.json") or die("falta script/narration.json")
    src = rj(case / "research/sources.json", {"sources": [], "facts": []})
    ids = {x["id"] for x in src["sources"]}
    facts = {x["id"]: x for x in src["facts"]}
    err, warn, sc = [], [], nar.get("scenes") or []
    if not sc:
        return nar, ["nenhuma cena"], []
    seen, prev = set(), 0.0
    for s in sc:
        i = s.get("id", "?")
        for k in REQ:
            if k not in s:
                err.append(f"{i}: falta o campo {k}")
        if any(k not in s for k in REQ):
            continue
        if not re.fullmatch(r"[A-Za-z0-9_-]+", i) or i in seen:
            err.append(f"{i}: id invalido ou repetido")
        seen.add(i)
        if s["end_s"] <= s["start_s"] or abs(s["start_s"] - prev) > .15:
            err.append(f"{i}: tempo fora de ordem (comeca em {s['start_s']}, a anterior terminou em {prev})")
        prev = s["end_s"]
        if s["overlay_style"] not in STYLES:
            err.append(f"{i}: overlay_style desconhecido: {s['overlay_style']}")
        if s.get("layout") and s["layout"] not in LAYOUTS:
            err.append(f"{i}: layout desconhecido: {s['layout']}")
        if s.get("transition") and s["transition"] not in ("fade", "whip", "flash", "cut"):
            err.append(f"{i}: transition desconhecida: {s['transition']}")
        if s.get("illustration"):
            err.append(f"{i}: desenho nao e aceito, use foto ou video real em media_ids")
        if s.get("move") and s["move"] not in MOVES:
            err.append(f"{i}: move desconhecido: {s['move']}")
        if set(aslist(s.get("sfx"))) - SFX:
            err.append(f"{i}: sfx desconhecido: {s['sfx']}")
        if s["overlay_style"] == "counter" and not isinstance((s.get("count") or {}).get("to"), int):
            err.append(f"{i}: counter precisa de count, ex.: {{\"from\": 1, \"to\": 10}}")
        for m, p in (s.get("focus") or {}).items():
            if not (isinstance(p, dict) and all(isinstance(p.get(k), (int, float)) and 0 <= p[k] <= 1 for k in "xy")):
                err.append(f"{i}: focus de {m} precisa de x e y entre 0 e 1")
        refs, status = aslist(s["source_refs"]), s.get("claim_status", "fact")
        for r in refs:
            if r not in ids and r not in facts:
                err.append(f"{i}: source_ref {r} nao existe em sources.json")
            elif r in facts:
                f = facts[r]
                if not f.get("source_refs") or any(x not in ids for x in f["source_refs"]):
                    err.append(f"{i}: o fato {r} nao aponta para fonte valida")
                if f["status"] != "confirmed" and status == "fact":
                    err.append(f"{i}: usa {r} ({f['status']}) mas esta marcada como fato")
        if status != "editorial" and not refs:
            err.append(f"{i}: sem fonte (ou marque claim_status: editorial)")
        if status in ("disputed", "hypothesis") and not HEDGE.search(s["voiceover_pt"]):
            err.append(f"{i}: versao ou hipotese sem atribuicao na fala (use 'segundo', 'alegou', 'teria')")
        if s["overlay_style"] == "quote" and not any(facts.get(r, {}).get("quote_verified") for r in refs):
            err.append(f"{i}: citacao sem quote_verified em sources.json")
    if err:
        return nar, err, warn
    for x in src["sources"]:
        if not x.get("opened"):
            warn.append(f"fonte {x['id']} nao foi marcada como aberta e lida")
    total, target = sc[-1]["end_s"], nar.get("target_duration_s") or sc[-1]["end_s"]
    n = sum(words(s["voiceover_pt"]) for s in sc)
    wpm = n / total * 60
    if not 120 <= wpm <= 165:
        warn.append(f"ritmo de {wpm:.0f} palavras/min (alvo 130 a 155)")
    if abs(total - target) > target * .12:
        warn.append(f"duracao planejada {total:.0f}s, alvo {target}s")
    if words(sc[0]["voiceover_pt"]) > 22 or sc[0]["end_s"] > 8.5:
        warn.append("gancho passa de 8s: encurte a primeira cena")
    if sc[-1]["overlay_style"] != "cta":
        err.append("a ultima cena precisa de overlay_style cta")
    if not nar.get("open_question"):
        warn.append("falta open_question: o que ficou em aberto, ou por que o caso esta encerrado")
    text = " ".join(s["voiceover_pt"] for s in sc)
    for rx, num, msg in SUPPORT:
        if rx.search(text) and num not in (nar.get("support_note") or ""):
            warn.append(f"o tema pede aviso de apoio: support_note = '{msg}'")
    return nar, err, warn


def draft(case, nar, warn):
    n = sum(words(s["voiceover_pt"]) for s in nar["scenes"])
    total = nar["scenes"][-1]["end_s"]
    lab = {"fact": "Fato", "disputed": "Versão em disputa", "hypothesis": "Hipótese", "editorial": "Texto do canal"}
    out = [f"# {nar['title']}", "", f"{total:.0f} s, {n} palavras, {n / total * 60:.0f} palavras por minuto", ""]
    for s in nar["scenes"]:
        out += [f"## {s['id']} ({s['start_s']:.1f} a {s['end_s']:.1f} s)", "", s["voiceover_pt"], "",
                f"- Título na tela: {s['on_screen_title'] or 'nenhum'} ({s['overlay_style']})",
                f"- Imagem: {', '.join(aslist(s.get('media_ids')) or aslist(s['visual_query']))}",
                f"- {lab[s.get('claim_status', 'fact')]}. Fontes: {', '.join(aslist(s['source_refs'])) or 'nenhuma'}", ""]
    out += ["## Em aberto", "", nar.get("open_question") or "Não informado", ""]
    if warn:
        out += ["## Avisos", ""] + [f"- {w}" for w in warn] + [""]
    src = rj(case / "research/sources.json", {"sources": []})
    out += ["## Fontes", ""] + [f"- {x['id']}: {x['title']} ({x.get('publisher') or 'sem editor'}) {x['url']}" for x in src["sources"]]
    (case / "script/script_draft.md").write_text("\n".join(out) + "\n", "utf-8")


def approve(case, mode):
    wj(case / "script/approval.json", {"sha256": sha(rj(case / "script/narration.json")), "mode": mode, "at": datetime.now().isoformat(timespec="seconds")})


def approved(case):
    a = rj(case / "script/approval.json")
    return bool(a) and a["sha256"] == sha(rj(case / "script/narration.json"))
