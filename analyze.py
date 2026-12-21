"""Passo 2: analisi deterministica (nessun modello AI): ricerca parole, estrazione frasi, immagini pagina."""
import hashlib, json, re
from datetime import datetime
import fitz  # PyMuPDF
from common import ROOT, TZ, load_config, norm, kw_pattern, slug

SPEZZA_FRASI = re.compile(r"(?<=[.!?])\s+|\n\s*\n")


def nome_testata(titolo, parola):
    stem = re.sub(re.escape(parola), "", titolo.rsplit(".", 1)[0], flags=re.I)
    return re.sub(r"\s+", " ", stem.replace("_", " ").replace("-", " ")).strip()


def analyze():
    cfg = load_config()
    kws = cfg["parole_chiave"]
    pats = {k: kw_pattern(k) for k in kws}
    work = ROOT / cfg["cartella_lavoro"]
    manifest_path = work / "manifest.json"
    manifest = json.loads(manifest_path.read_text(encoding="utf-8")) if manifest_path.exists() else []
    img_root = work / "immagini"
    zoom = cfg["dpi"] / 72

    risultati, errori, senza_testo, visti = [], [], [], set()
    testate_trovate = set()

    for it in manifest:
        testata = nome_testata(it["titolo"], cfg["parola_titolo"])
        testate_trovate.add(norm(testata))
        try:
            doc = fitz.open(work / "pdf" / it["file"])
        except Exception as e:
            errori.append({"testata": testata, "file": it["file"], "errore": str(e)})
            continue
        cartella = img_root / slug(testata)
        cartella.mkdir(parents=True, exist_ok=True)

        for n, page in enumerate(doc, 1):
            testo = page.get_text("text")
            if len(testo.strip()) < 30:
                senza_testo.append({"testata": testata, "pagina": n, "file": it["file"]})
                continue
            t_norm = norm(testo)
            argomenti = [k for k in kws if pats[k].search(t_norm)]
            if not argomenti:
                continue
            frasi = [f.strip() for f in SPEZZA_FRASI.split(testo) if len(f.strip()) >= 20]
            pertinenti = [f for f in frasi if any(pats[k].search(norm(f)) for k in argomenti)]
            if not pertinenti:
                pertinenti = [testo.strip()[:300]]
            sintesi = " ".join(pertinenti[:3])[: cfg["sintesi_max_caratteri"]]

            chiave = hashlib.sha1((norm(testata) + "|" + norm(sintesi)).encode()).hexdigest()
            if chiave in visti:                             # duplicato dello stesso articolo
                continue
            visti.add(chiave)

            png = cartella / f"p{n:03d}.png"
            page.get_pixmap(matrix=fitz.Matrix(zoom, zoom)).save(png)
            risultati.append({
                "testata": testata,
                "pagina": n,
                "argomenti": argomenti,
                "sintesi": sintesi,
                "immagine": str(png.relative_to(work).as_posix()),
                "file": it["file"],
                "link": it["link"],
            })
        doc.close()

    attesi = cfg.get("quotidiani_attesi", [])
    non_disponibili = [p for p in attesi if norm(p) not in testate_trovate]

    risultati.sort(key=lambda r: (norm(r["testata"]), r["pagina"]))
    out = {
        "generato": datetime.now(TZ).strftime("%d/%m/%Y %H:%M"),
        "parole_chiave": kws,
        "risultati": risultati,
        "non_disponibili": non_disponibili,
        "errori": errori,
        "senza_testo": senza_testo,
    }
    (work / "risultati.json").write_text(json.dumps(out, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"Pagine pertinenti: {len(risultati)} | non disponibili: {len(non_disponibili)} | "
          f"errori: {len(errori)} | pagine senza testo: {len(senza_testo)}")
