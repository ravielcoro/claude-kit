#!/usr/bin/env python3
"""Busca de acervo com triagem de direitos. Ver SKILL.md. Usa so a biblioteca padrao + Pillow."""
import argparse, base64, hashlib, html, io, json, os, re, shutil, subprocess, sys, time
import urllib.error, urllib.parse, urllib.request
from datetime import datetime, timezone
from pathlib import Path

CLASSES = ("public_domain_or_cc", "official_doc_review", "editorial_reference_only", "user_provided")
IMG = (".jpg", ".jpeg", ".png", ".webp", ".tif", ".tiff")
VID = (".mp4", ".mov", ".webm", ".m4v")
PORTRAIT = re.compile(r"\b(portrait|retrato|headshot|mugshot|selfie)\b", re.I)


def load_env(case):
    env = {}
    for d in [Path(__file__).resolve().parent.parent, *reversed([case, *case.parents][:5])]:
        f = d / ".env"
        if f.is_file():
            for line in f.read_text(encoding="utf-8").splitlines():
                m = re.match(r"\s*(?:export\s+)?([A-Z0-9_]+)\s*=\s*(.*?)\s*$", line)
                if m and m[2]:
                    env[m[1]] = m[2].strip("\"'")
    env.update({k: v for k, v in os.environ.items() if v})
    return env


def now():
    return datetime.now(timezone.utc).isoformat(timespec="seconds")


def clean(s):
    return re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", " ", str(s or "")))).strip() or None


class Busy(Exception):
    """Acervo respondeu com erro: nao confundir com busca vazia."""


class Paused(Exception):
    """O acervo pediu uma pausa longa (Retry-After). Respeitar: parar e tentar depois."""
    def __init__(self, seconds):
        super().__init__(f"o acervo pediu pausa de {seconds}s; rode 'download' depois disso")


class Net:
    def __init__(self, env):
        contact = env.get("ARCHIVE_CONTACT") or "https://github.com/"
        self.ua = f"DossierResearch/1.0 ({contact}; personal documentary research tool) python-urllib"

    def get(self, url, headers=None, limit=60_000_000):
        if not url.startswith(("https://", "http://")):
            raise ValueError("URL nao suportada")
        for n in range(3):
            try:
                req = urllib.request.Request(url, headers={"User-Agent": self.ua, **(headers or {})})
                with urllib.request.urlopen(req, timeout=40) as r:
                    data = r.read(limit + 1)
                if len(data) > limit:
                    raise ValueError("arquivo grande demais")
                return data
            except urllib.error.HTTPError as e:
                if e.code not in (429, 503) or n == 2:
                    raise
                wait = e.headers.get("Retry-After", "")
                wait = int(wait) if wait.isdigit() else 5 * (n + 1)
                if wait > 60:
                    raise Paused(wait) from None
                time.sleep(wait)

    def json(self, base, params, headers=None):
        return json.loads(self.get(base + "?" + urllib.parse.urlencode(params, doseq=True), headers))


def classify(lic, url="", page=""):
    """Na duvida, nao libera."""
    s = f"{lic or ''} {url or ''}".lower()
    nc_nd = re.search(r"\b(nc|nd)\b|noncommercial|noderiv", s.replace("-", " ").replace("/", " "))
    if not nc_nd and re.search(r"public domain|publicdomain|\bcc0\b|\bpd\b|\bcc[ -]by\b|licenses/by(-sa)?/|no known copyright", s):
        return "public_domain_or_cc"
    if re.search(r"\.(gov|jus|leg|mp|def)\.br(/|$)|\.gov(/|$)", page or ""):
        return "official_doc_review"
    return "editorial_reference_only"


def wikimedia(net, env, q, n):
    gen = (dict(generator="categorymembers", gcmtitle=q, gcmtype="file", gcmlimit=n * 3) if q.startswith("Category:")
           else dict(titles=q) if q.startswith("File:")
           else dict(generator="search", gsrsearch=q, gsrnamespace=6, gsrlimit=n * 2))
    for tent in range(4):
        d = net.json("https://commons.wikimedia.org/w/api.php", dict(
            action="query", format="json", prop="imageinfo", iiprop="url|size|mime|extmetadata", iiurlwidth=1920, **gen))
        if "error" not in d:
            break
        if "busy" not in d["error"]["code"] or tent == 3:
            raise Busy(d["error"]["code"])
        time.sleep(4 * (tent + 1))
    for p in sorted(d.get("query", {}).get("pages", {}).values(), key=lambda p: p.get("index", 0)):
        i = (p.get("imageinfo") or [{}])[0]
        if not str(i.get("mime", "")).startswith("image/") or "svg" in i["mime"]:
            continue
        e = {k: v.get("value") for k, v in (i.get("extmetadata") or {}).items()}
        yield dict(title=p["title"].removeprefix("File:"), page_url=i["descriptionurl"],
                   file_url=i["url"] if i.get("size", 0) < 40_000_000 else i.get("thumburl"), author=clean(e.get("Artist")),
                   date=clean(e.get("DateTimeOriginal")), license=clean(e.get("LicenseShortName")),
                   license_url=e.get("LicenseUrl"), width=i["width"], height=i["height"],
                   people_flag="personality" in str(e.get("Restrictions", "")) or
                   bool(PORTRAIT.search(p["title"] + " " + str(e.get("Categories", "")))))


def internet_archive(net, env, q, n):
    d = net.json("https://archive.org/advancedsearch.php", {
        "q": f"title:({q}) AND mediatype:image AND licenseurl:http*", "fl[]": ["identifier", "title", "creator", "date", "licenseurl"],
        "rows": n, "output": "json"})
    for x in d["response"]["docs"]:
        i = x["identifier"]
        files = net.json(f"https://archive.org/metadata/{urllib.parse.quote(i)}", {}).get("files", [])
        f = next((f for f in files if f["name"].lower().endswith(IMG[:3])), None)
        if f:
            yield dict(title=clean(x.get("title")), page_url=f"https://archive.org/details/{i}",
                       file_url=f"https://archive.org/download/{i}/{urllib.parse.quote(f['name'])}",
                       author=clean(x.get("creator")), date=clean(x.get("date")), license=None,
                       license_url=x.get("licenseurl"), people_flag=bool(PORTRAIT.search(str(x.get("title")))))


def europeana(net, env, q, n):
    d = net.json("https://api.europeana.eu/record/v2/search.json", dict(
        wskey=env["EUROPEANA_API_KEY"], query=q, rows=n, media="true", qf="TYPE:IMAGE", profile="rich"))
    for x in d.get("items", []):
        t = (x.get("title") or [""])[0]
        r = (x.get("rights") or [None])[0]
        yield dict(title=clean(t), page_url=x.get("guid", "").split("?")[0], file_url=(x.get("edmIsShownBy") or [None])[0],
                   author=clean((x.get("dcCreator") or [None])[0]), date=clean((x.get("year") or [None])[0]),
                   license=r, license_url=r, people_flag=bool(PORTRAIT.search(t)))


OI = "https://storage.googleapis.com/openimages/"
PEOPLE = {"person", "man", "woman", "boy", "girl", "child", "baby", "face", "people", "human face", "human body", "human head", "crowd", "portrait", "selfie", "toddler", "infant", "smile"}


def openimages_index():
    """Monta uma vez o indice local do Open Images (fotos reais, CC BY 2.0). Baixa uns 180 MB e guarda bem menos."""
    import csv, sqlite3, tempfile
    d = Path(os.environ.get("DOSSIER_CACHE", Path.home() / ".cache/dossier")) / "openimages"
    d.mkdir(parents=True, exist_ok=True)
    db = d / "indice.db"
    if db.exists():
        return sqlite3.connect(db)
    print("  montando o indice do Open Images, so desta vez...")
    tmp = d / "indice.tmp"
    tmp.unlink(missing_ok=True)
    con = sqlite3.connect(tmp)
    con.executescript("create table img(id text primary key, sub text, page text, lic text, author text, title text); create table lab(name text, id text);")
    with tempfile.TemporaryDirectory(dir=d) as td:
        def rows(url):
            f = Path(td) / "x.csv"
            with urllib.request.urlopen(url, timeout=120) as a, open(f, "wb") as b:
                shutil.copyfileobj(a, b)
            with open(f, newline="", encoding="utf-8") as h:
                yield from csv.DictReader(h)
        names = {x["LabelName"]: x["DisplayName"].lower() for x in rows(OI + "v7/oidv7-class-descriptions.csv")}
        for sub, lab in (("validation", "val"), ("test", "test")):
            con.executemany("insert or ignore into img values(?,?,?,?,?,?)", ((x["ImageID"], sub, x["OriginalLandingURL"], x["License"], x["Author"], x["Title"])
                                                                               for x in rows(f"{OI}2018_04/{sub}/{sub}-images-with-rotation.csv")))
            con.executemany("insert into lab values(?,?)", ((names.get(x["LabelName"], ""), x["ImageID"])
                                                             for x in rows(f"{OI}v7/oidv7-{lab}-annotations-human-imagelabels.csv") if float(x["Confidence"]) == 1))
    con.executescript("create index a on lab(name); create index b on lab(id);")
    con.commit()
    con.close()
    tmp.rename(db)
    return sqlite3.connect(db)


def openimages(net, env, q, n):
    """Foto ilustrativa por assunto. A busca casa palavras em ingles com as etiquetas do acervo: 'lighthouse fog'."""
    con, low = openimages_index(), q.lower()
    if low.startswith("id:"):  # foto escolhida: id:daf532b9895cdcf5
        x = con.execute("select * from img where id=?", (low[3:].strip(),)).fetchone()
        if x:
            labs = {y[0] for y in con.execute("select name from lab where id=?", (x[0],))}
            yield dict(title=x[5] or x[0], page_url=x[2], file_url=f"https://open-images-dataset.s3.amazonaws.com/{x[1]}/{x[0]}.jpg", author=x[4], date=None,
                       license="CC BY 2.0" if "licenses/by/2.0" in x[3] else x[3], license_url=x[3], people_flag=bool(labs & PEOPLE))
        return
    ws = re.findall(r"[a-z]+", low)
    terms = {" ".join(ws[i:j]) for i in range(len(ws)) for j in range(i + 1, min(len(ws), i + 3) + 1)}
    known = [x[0] for x in con.execute(f"select distinct name from lab where name in ({','.join('?' * len(terms))})", sorted(terms))]
    if not known:
        return
    # etiqueta rara vale mais: 'lighthouse' pesa mais que 'sky'
    w = {k: 1 / con.execute("select count(*) from lab where name=?", (k,)).fetchone()[0] ** .5 for k in known}
    score = {}
    for k in known:
        for (i,) in con.execute("select distinct id from lab where name=?", (k,)):
            score[i] = score.get(i, 0) + w[k]
    # a primeira palavra conhecida e o assunto: tem de estar na foto
    main = min(known, key=lambda k: (low.find(k), -len(k)))
    must = {x[0] for x in con.execute("select id from lab where name=?", (main,))}
    score = {i: s for i, s in score.items() if i in must}
    got = 0
    for i in sorted(score, key=lambda i: (-score[i], i)):
        labs = {x[0] for x in con.execute("select name from lab where id=?", (i,))}
        if labs & PEOPLE and not set(known) & PEOPLE:
            continue
        x = con.execute("select * from img where id=?", (i,)).fetchone()
        if not x:
            continue
        yield dict(title=f"{x[5] or i} ({', '.join(sorted(labs & set(known)))})", page_url=x[2], file_url=f"https://open-images-dataset.s3.amazonaws.com/{x[1]}/{i}.jpg",
                   author=x[4], date=None, license="CC BY 2.0" if "licenses/by/2.0" in x[3] else x[3], license_url=x[3], people_flag=bool(labs & PEOPLE))
        got += 1
        if got >= n:
            return


def brave(net, env, q, n):
    d = json.loads(net.get("https://api.search.brave.com/res/v1/web/search?" + urllib.parse.urlencode(
        dict(q=q, count=n, country="BR", search_lang="pt-br")), {"X-Subscription-Token": env["BRAVE_API_KEY"], "Accept": "application/json"}))
    for x in d.get("web", {}).get("results", []):
        yield dict(title=clean(x["title"]), page_url=x["url"], file_url=None, author=None, date=clean(x.get("age")),
                   license=None, license_url=None, people_flag=False)


PROVIDERS = dict(wikimedia=wikimedia, internet_archive=internet_archive, openimages=openimages, europeana=europeana, brave=brave)
NEEDS = dict(europeana="EUROPEANA_API_KEY", brave="BRAVE_API_KEY")


class Case:
    def __init__(self, path):
        self.dir = Path(path).resolve()
        self.res = self.dir / "research"
        self.media = self.res / "media"
        self.media.mkdir(parents=True, exist_ok=True)
        self.file = self.res / "media_manifest.json"
        self.man = json.loads(self.file.read_text("utf-8")) if self.file.exists() else {"items": []}
        self.log = []
        src = self.res / "sources.json"
        if not src.exists():
            src.write_text(json.dumps({"case": self.dir.name, "sources": [], "facts": []}, ensure_ascii=False, indent=2), "utf-8")

    def find(self, i):
        x = next((x for x in self.man["items"] if x["id"] == i), None)
        if not x:
            sys.exit(f"id nao encontrado: {i}")
        return x

    def skip(self, what, why):
        self.log.append(f"- {now()} | {what} | {why}")
        print("  pulado:", what, "|", why)

    def add(self, **k):
        n = 1 + max([int(x["id"][1:]) for x in self.man["items"]] or [0])
        base = dict(id=f"m{n:03d}", scene_ids=[], provider=None, title=None, page_url=None, file_url=None, local_file=None,
                    author=None, date=None, license=None, license_url=None, rights_class="editorial_reference_only", relation="referencia", relation_proof=None,
                    usable_in_render=False, approved_by_user=None, people_flag=False, sha256=None, width=None, height=None,
                    orientation=None, label=None, credit=None, ocr_text=None, fetched_at=now())
        base.update(k)
        lic = base["license"] or base["license_url"]
        base["credit"] = base["credit"] or " / ".join(str(v) for v in (base["title"], base["author"], lic, base["page_url"]) if v)
        self.man["items"].append(base)
        return base

    def save(self):
        self.man["updated_at"] = now()
        self.file.write_text(json.dumps(self.man, ensure_ascii=False, indent=2), "utf-8")
        f = self.res / "skipped_log.md"
        old = f.read_text("utf-8") if f.exists() else "# Itens pulados\n\n"
        f.write_text(old + "".join(l + "\n" for l in self.log), "utf-8")
        sheet(self)


def store(case, data, ext, item, ocr=False):
    from PIL import Image, ImageOps
    Image.MAX_IMAGE_PIXELS = 200_000_000
    im = ImageOps.exif_transpose(Image.open(io.BytesIO(data)))
    im.load()
    item.update(sha256=hashlib.sha256(data).hexdigest(), width=im.width, height=im.height,
                orientation="horizontal" if im.width > im.height * 1.05 else "vertical" if im.height > im.width * 1.05 else "quadrada")
    if max(im.size) > 3000 or ext in (".tif", ".tiff"):  # copia leve; o SHA-256 e o tamanho sao do original
        im = im.convert("RGB")
        im.thumbnail((3000, 3000))
        b = io.BytesIO()
        im.save(b, "JPEG", quality=92)
        data, ext = b.getvalue(), ".jpg"
    p = case.media / f"{item['id']}{ext}"
    p.write_bytes(data)
    item["local_file"] = str(p.relative_to(case.dir))
    if ocr:
        if shutil.which("tesseract"):
            r = subprocess.run(["tesseract", str(p), "stdout", "-l", "por"], capture_output=True, text=True, timeout=120)
            item["ocr_text"] = clean(r.stdout)
        else:
            case.skip(item["id"], "OCR: tesseract nao instalado")


def store_video(case, f, item):
    r = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries", "stream=width,height:stream_side_data=rotation:format=duration", "-of", "json", str(f)], capture_output=True, text=True)
    d = json.loads(r.stdout or "{}")
    if r.returncode or not d.get("streams"):
        case.man["items"].remove(item)
        sys.exit("nao consegui ler o video")
    s = d["streams"][0]
    w, h = s["width"], s["height"]
    if any(abs(int(x.get("rotation", 0))) % 180 == 90 for x in s.get("side_data_list", [])):
        w, h = h, w  # video de celular gravado em pe
    p = case.media / f"{item['id']}{f.suffix.lower()}"
    shutil.copyfile(f, p)
    dur = float(d["format"]["duration"])
    item.update(kind="video", duration=round(dur, 2), sha256=hashlib.sha256(p.read_bytes()).hexdigest(), width=w, height=h,
                orientation="horizontal" if w > h * 1.05 else "vertical" if h > w * 1.05 else "quadrada", local_file=str(p.relative_to(case.dir)))
    thumb = case.media / f"{item['id']}_thumb.jpg"
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", str(dur * .3), "-i", str(p), "-frames:v", "1", str(thumb)], check=True)
    item["thumb"] = str(thumb.relative_to(case.dir))


def read_marks(f, item):
    """Linhas do grifo, em fracao da imagem. Vem do dados.json de print/capturar.js ou print/importar.js."""
    d = json.loads(Path(f).read_text("utf-8"))
    im = d["arquivos"].get("manchete") or sys.exit("dados.json sem manchete")
    if im["sha256"] != item["sha256"]:
        sys.exit("o dados.json nao e desta imagem: use o manchete.png da mesma pasta")
    if any("ENCOBERTA" in a for a in d.get("avisos", [])):
        sys.exit("manchete encoberta: tire outro print")
    W, H = im["largura"], im["altura"]
    item["marks"] = [{k: round(v / (W if k in "xw" else H), 4) for k, v in x["em_manchete_png"].items() if k in "xywh"} for x in d["grifo"]["linhas"]]
    item["title"] = item["title"] or d.get("titulo")
    item["page_url"] = item["page_url"] or d.get("url")
    item["date"] = item["date"] or d.get("data_publicacao")
    item["author"] = item["author"] or d.get("veiculo")


def fetch_item(case, net, item, ocr=False):
    """Baixa um item livre. Devolve False se o acervo pediu pausa."""
    try:
        ext = Path(urllib.parse.urlparse(item["file_url"]).path).suffix.lower()
        store(case, net.get(item["file_url"]), ext if ext in IMG else ".jpg", item, ocr)
        item["usable_in_render"] = True
    except Paused as e:
        case.skip(item["id"], str(e))
        return False
    except Exception as e:
        case.skip(item["id"], f"download falhou ({type(e).__name__}: {str(e)[:100]})")
    time.sleep(2)
    return True


def cmd_download(a, case, env):
    net = Net(env)
    ids = re.findall(r"m\d+", a.ids or "")
    for x in case.man["items"]:
        if x["local_file"] or x["people_flag"] or not x["file_url"] or x["rights_class"] != "public_domain_or_cc" or (ids and x["id"] not in ids):
            continue
        if not fetch_item(case, net, x, a.ocr):
            break
        print(x["id"], "ok" if x["local_file"] else "falhou")


def scenes_of(case, only, query):
    if query:
        return [(only or "geral", [query])]
    f = case.dir / "script" / "narration.json"
    if not f.exists():
        sys.exit("Sem script/narration.json: passe --query")
    out = []
    for s in json.loads(f.read_text("utf-8"))["scenes"]:
        q = s.get("visual_query") or []
        if (not only or s["id"] == only) and q:
            out.append((s["id"], [q] if isinstance(q, str) else q))
    return out


def cmd_search(a, case, env):
    net = Net(env)
    maxn = a.max or int(env.get("ARCHIVE_MAX_PER_SCENE", 6))
    minw = int(env.get("ARCHIVE_MIN_WIDTH", 800))
    provs = (a.providers or env.get("ARCHIVE_PROVIDERS") or "wikimedia,internet_archive,openimages,europeana,brave").split(",")
    dead, paused = set(), set()
    for sid, queries in scenes_of(case, a.scene, a.query):
        got = 0
        for q in queries:
            for name in map(str.strip, provs):
                if name in dead or got >= maxn or (q.startswith("id:") and name != "openimages"):
                    continue
                if name not in PROVIDERS or (name in NEEDS and not env.get(NEEDS[name])):
                    case.skip(name, "provedor desconhecido" if name not in PROVIDERS else f"sem {NEEDS[name]} no .env")
                    dead.add(name)
                    continue
                print(f"[{sid}] {name}: {q}")
                try:
                    found = list(PROVIDERS[name](net, env, q, maxn))
                except Exception as e:
                    msg = re.sub(r"(wskey|key|token)=[^&\s]+", r"\1=***", str(e))
                    case.skip(name, f"falhou ({type(e).__name__}: {msg[:120]})")
                    if not isinstance(e, Busy):
                        dead.add(name)
                    continue
                if not found:
                    case.skip(f"{name}: {q}", "busca sem resultado")
                for r in found:
                    if got >= maxn:
                        break
                    dup = next((x for x in case.man["items"] if x["page_url"] == r["page_url"]), None)
                    if dup:
                        if sid not in dup["scene_ids"]:
                            dup["scene_ids"].append(sid)
                        continue
                    if r.get("width") and r["width"] < minw:
                        case.skip(r["title"], f"largura {r['width']} menor que {minw}")
                        continue
                    cls = classify(r["license"], r["license_url"], r["page_url"])
                    item = case.add(scene_ids=[sid], provider=name, rights_class=cls, **r)
                    got += 1
                    if r["people_flag"]:
                        case.skip(item["id"], "possivel retrato: nao baixado; o usuario pode anexar")
                    elif cls != "public_domain_or_cc" or not r["file_url"]:
                        case.skip(item["id"], f"{cls}: so o link foi guardado")
                    else:
                        if name not in paused and not fetch_item(case, net, item, a.ocr):
                            paused.add(name)
        print(f"[{sid}] {got} novo(s)")


def cmd_import(a, case, env):
    f = Path(a.file)
    if f.suffix.lower() not in IMG + VID:
        sys.exit("formato nao suportado: use jpg, png, webp, tif, mp4, mov ou webm")
    item = case.add(scene_ids=[a.scene] if a.scene else [], provider="usuario", title=a.title or (None if a.marks else f.stem), page_url=a.source_url,
                    author=a.author, date=a.date, license=a.license, rights_class=a.rights)
    if f.suffix.lower() in VID:
        store_video(case, f, item)
    else:
        store(case, f.read_bytes(), f.suffix.lower(), item, a.ocr)
    if a.marks:
        try:
            read_marks(a.marks, item)
        except SystemExit:
            case.man["items"].remove(item)
            raise
        item["credit"] = " / ".join(str(v) for v in (item["title"], item["author"], item["date"], item["page_url"]) if v)
    item["usable_in_render"] = a.rights in ("user_provided", "public_domain_or_cc")
    print(item["id"], item["rights_class"], "usavel:", item["usable_in_render"])


def cmd_addref(a, case, env):
    item = case.add(scene_ids=[a.scene] if a.scene else [], provider="referencia", title=a.title, page_url=a.url,
                    rights_class="official_doc_review" if classify(None, "", a.url) == "official_doc_review" else "editorial_reference_only")
    print(item["id"], item["rights_class"])


def cmd_label(a, case, env):
    case.find(a.id)["label"] = a.text


def cmd_relate(a, case, env):
    """Diz se a imagem e do proprio caso. Exige a prova: o que na pagina de origem mostra isso."""
    for i in re.findall(r"m\d+", a.ids):
        x = case.find(i)
        if a.type == "caso" and x["provider"] == "openimages":
            sys.exit(f"{i}: foto de banco generico nunca e imagem do caso")
        if a.type == "caso" and len(a.proof or "") < 15:
            sys.exit("diga em --proof o que, na pagina de origem, prova que a imagem e do caso")
        x["relation"], x["relation_proof"] = a.type, a.proof
        print(i, a.type)


def cmd_approve(a, case, env):
    ids = json.loads(Path(a.json).read_text("utf-8"))["approved"] if a.json else re.findall(r"m\d+", a.ids or "")
    for i in ids:
        x = case.find(i)
        x["approved_by_user"] = now()
        x["usable_in_render"] = bool(x["local_file"])
        print(i, "liberado" if x["local_file"] else "aprovado, mas falta o arquivo: peca ao usuario e use import")


def sheet(case):
    from PIL import Image, ImageOps
    names = {"public_domain_or_cc": "Livre (domínio público ou CC)", "official_doc_review": "Documento oficial: revisar",
             "editorial_reference_only": "Só referência: sem licença clara", "user_provided": "Enviado por voce"}
    cards = []
    for x in case.man["items"]:
        img = "<div class=no>sem arquivo local</div>"
        pic = x.get("thumb") or x["local_file"]
        if pic and (case.dir / pic).exists():
            im = ImageOps.exif_transpose(Image.open(case.dir / pic)).convert("RGB")
            im.thumbnail((520, 520))
            b = io.BytesIO()
            im.save(b, "JPEG", quality=72)
            img = f'<img alt="" src="data:image/jpeg;base64,{base64.b64encode(b.getvalue()).decode()}">'
        e = lambda v: html.escape(str(v or "não informado"))
        link = f'<a href="{html.escape(x["page_url"])}" rel="noopener" target="_blank">abrir a página</a>' if str(x["page_url"]).startswith("http") else ""
        flag = "<p class=warn>Possível retrato de pessoa</p>" if x["people_flag"] else ""
        cards.append(f'<label class="c {x["rights_class"]}">{img}<div class=b><div class=r><input type=checkbox value="{x["id"]}"'
                     f'{" checked" if x["usable_in_render"] else ""}><b>{x["id"]}</b><span>cena {e(", ".join(x["scene_ids"]))}</span></div>'
                     f'<p class=t>{e(x["title"])}</p><p><b>{"DO CASO: " + e(x.get("relation_proof")) if x.get("relation") == "caso" else "SÓ REFERÊNCIA"}</b></p><p><i>{names[x["rights_class"]]}</i></p>{flag}<p>Autor: {e(x["author"])}<br>Data: {e(x["date"])}<br>'
                     f'Licença: {e(x["license"] or x["license_url"])}<br>{x["width"] or "?"} x {x["height"] or "?"} px</p>{link}</div></label>')
    doc = """<!DOCTYPE html><html lang="pt-BR"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Aprovação de imagens</title><style>
body{margin:0;background:#14110f;color:#eee6d8;font:16px/1.45 system-ui,sans-serif;padding:20px 16px 120px}h1{font-size:22px;margin:0 0 6px}
.g{display:grid;grid-template-columns:repeat(auto-fill,minmax(260px,1fr));gap:14px;margin-top:18px}
.c{background:#211c18;border-radius:8px;overflow:hidden;display:block}.c img{width:100%;height:210px;object-fit:contain;background:#000;display:block}
.no{height:90px;display:grid;place-items:center;background:#0c0a09;color:#a99}.b{padding:12px 14px}.b p{margin:6px 0;overflow-wrap:anywhere}
.r{display:flex;gap:10px;align-items:center}.r input{width:24px;height:24px;accent-color:#d9363a}.t{font-weight:600}
.public_domain_or_cc i,.user_provided i{color:#8fce8f}.official_doc_review i{color:#e8c46a}.editorial_reference_only i,.warn{color:#ff9b8f}a{color:#f0b7a5}
.bar{position:fixed;left:0;right:0;bottom:0;background:#000d;padding:12px 16px;display:flex;gap:10px}
button{flex:1;font:600 16px system-ui;padding:14px;border:0;border-radius:8px;background:#c62f33;color:#fff}#o{position:fixed;bottom:76px;left:16px;right:16px;background:#fff;color:#111;padding:10px;border-radius:6px;display:none;user-select:all}
</style><h1>Aprovação de imagens</h1><p>Marque o que pode entrar no vídeo, toque em copiar e cole no chat. Aprovar não cria licença: itens sem licença clara são por sua conta.</p>
<div class="g">""" + "".join(cards) + """</div><div id="o"></div><div class="bar"><button id="k">Copiar aprovação</button></div><script>
document.getElementById('k').onclick=async e=>{const t='APROVAR: '+([...document.querySelectorAll('input:checked')].map(i=>i.value).join(', ')||'nenhuma');
const o=document.getElementById('o');o.textContent=t;o.style.display='block';try{await navigator.clipboard.writeText(t);e.target.textContent='Copiado'}catch(_){e.target.textContent='Copie o texto acima'}}</script></html>"""
    (case.res / "contact_sheet.html").write_text(doc, "utf-8")


def main():
    p = argparse.ArgumentParser(description=__doc__)
    sub = p.add_subparsers(dest="cmd", required=True)
    def add(name, fn):
        s = sub.add_parser(name)
        s.add_argument("--case", required=True)
        s.set_defaults(fn=fn)
        return s
    s = add("search", cmd_search)
    s.add_argument("--scene"); s.add_argument("--query"); s.add_argument("--providers"); s.add_argument("--max", type=int); s.add_argument("--ocr", action="store_true")
    s = add("download", cmd_download); s.add_argument("--ids"); s.add_argument("--ocr", action="store_true")
    s = add("import", cmd_import)
    for o in ("--scene", "--title", "--source-url", "--author", "--date", "--license", "--marks"):
        s.add_argument(o)
    s.add_argument("--file", required=True); s.add_argument("--rights", choices=CLASSES, default="editorial_reference_only"); s.add_argument("--ocr", action="store_true")
    s = add("add-ref", cmd_addref); s.add_argument("--scene"); s.add_argument("--url", required=True); s.add_argument("--title", required=True)
    s = add("label", cmd_label); s.add_argument("--id", required=True); s.add_argument("--text", required=True)
    s = add("relate", cmd_relate); s.add_argument("--ids", required=True); s.add_argument("--type", choices=["caso", "referencia"], required=True); s.add_argument("--proof")
    s = add("approve", cmd_approve); s.add_argument("--ids"); s.add_argument("--json")
    add("sheet", lambda *_: None)
    a = p.parse_args()
    case = Case(a.case)
    try:
        a.fn(a, case, load_env(case.dir))
    finally:
        case.save()


if __name__ == "__main__":
    main()
