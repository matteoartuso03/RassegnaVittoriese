"""Passo 1: legge la chat Telegram e scarica i PDF di oggi il cui nome contiene la parola X1."""
import json, re
from datetime import datetime, time
from telethon import TelegramClient
from telethon.sessions import StringSession
from common import ROOT, TZ, load_config, oggi, sha256, slug


def parse_chat(valore):
    s = str(valore).strip()
    m = re.search(r"#(-?\d+)", s)
    if m:
        return int(m.group(1))
    if re.fullmatch(r"-?\d+", s):
        return int(s)
    return s


def message_link(chat, msg_id):
    if isinstance(chat, int) and str(chat).startswith("-100"):
        return f"https://t.me/c/{str(chat)[4:]}/{msg_id}"
    if isinstance(chat, str):
        return f"https://t.me/{chat.lstrip('@')}/{msg_id}"
    return f"messaggio {msg_id}"


async def fetch(chat_override=None):
    cfg = load_config()
    tg = cfg["telegram"]
    chat = parse_chat(chat_override or tg["chat"])
    inizio = datetime.combine(oggi(), time.min, tzinfo=TZ)
    pdf_dir = ROOT / cfg["cartella_lavoro"] / "pdf"
    pdf_dir.mkdir(parents=True, exist_ok=True)

    # In CI la sessione arriva come stringa dai Secrets; in locale può essere un file.
    session = StringSession(tg["session_string"]) if tg["session_string"] else str(ROOT / tg["session"])

    items, hash_visti = [], set()
    async with TelegramClient(session, tg["api_id"], tg["api_hash"]) as client:
        async for msg in client.iter_messages(chat):
            if msg.date < inizio:
                break
            if not msg.document or msg.document.mime_type != "application/pdf":
                continue
            nome = msg.file.name or f"messaggio_{msg.id}.pdf"
            if cfg["parola_titolo"].lower() not in nome.lower():
                continue
            dest = pdf_dir / f"{msg.id}_{slug(nome)}"
            await client.download_media(msg, file=dest)
            digest = sha256(dest)
            if digest in hash_visti:
                dest.unlink()
                continue
            hash_visti.add(digest)
            items.append({
                "file": dest.name,
                "titolo": nome,
                "sha256": digest,
                "ricevuto": msg.date.astimezone(TZ).isoformat(timespec="minutes"),
                "link": message_link(chat, msg.id),
            })

    (ROOT / cfg["cartella_lavoro"] / "manifest.json").write_text(
        json.dumps(items, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"PDF di oggi con '{cfg['parola_titolo']}' nel titolo: {len(items)}")
