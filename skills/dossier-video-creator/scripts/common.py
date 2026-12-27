import json, os, re, sys
from pathlib import Path

FPS, W, H = 30, 1080, 1920
SKILL = Path(__file__).resolve().parent.parent


def load_env(case):
    """Le .env da pasta do caso para cima. Nunca imprima os valores."""
    env = {}
    for d in reversed([case, *case.parents][:5]):
        f = d / ".env"
        if f.is_file():
            for line in f.read_text(encoding="utf-8").splitlines():
                m = re.match(r"\s*(?:export\s+)?([A-Z0-9_]+)\s*=\s*(.*?)\s*$", line)
                if m and m[2]:
                    env[m[1]] = m[2].strip("\"'")
    env.update({k: v for k, v in os.environ.items() if v})
    return env


def rj(p, default=None):
    p = Path(p)
    return json.loads(p.read_text("utf-8")) if p.exists() else default


def wj(p, d):
    p = Path(p)
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(json.dumps(d, ensure_ascii=False, indent=2), "utf-8")


def aslist(v):
    return [] if v in (None, "") else v if isinstance(v, list) else [v]


def die(msg):
    sys.exit("ERRO: " + msg)
