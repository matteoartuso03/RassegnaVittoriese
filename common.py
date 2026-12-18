import hashlib, json, os, re, unicodedata
from datetime import datetime
from pathlib import Path
from zoneinfo import ZoneInfo

ROOT = Path(__file__).resolve().parent
TZ = ZoneInfo("Europe/Rome")


def load_config():
    cfg = json.loads((ROOT / "config.json").read_text(encoding="utf-8"))
    tg = cfg["telegram"]
    # Segreti e override da variabili d'ambiente (GitHub Secrets)
    tg["api_id"] = int(os.environ.get("TG_API_ID") or tg["api_id"])
    tg["api_hash"] = os.environ.get("TG_API_HASH") or tg["api_hash"]
    tg["session_string"] = os.environ.get("TG_SESSION_STRING", "")
    tg["chat"] = os.environ.get("TG_CHAT") or tg["chat"]
    return cfg


def oggi():
    return datetime.now(TZ).date()


def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def norm(s):
    return unicodedata.normalize("NFKD", s).encode("ascii", "ignore").decode().lower()


def kw_pattern(parola):
    return re.compile(r"(?<![a-z0-9])" + re.escape(norm(parola)) + r"(?![a-z0-9])")


def slug(s):
    return re.sub(r"[^A-Za-z0-9._-]+", "_", s).strip("_")[:120] or "senza_nome"
