"""Passo 3: genera la rassegna HTML (pagina pubblica con pulsante di aggiornamento)."""
import html, json, os, shutil
from common import ROOT, load_config, norm

CSS = """
:root{--bg:#f4f5f8;--card:#ffffff;--text:#1d2330;--muted:#687084;--accent:#2f5bea;--accent2:#7b5cff;--border:#e2e5ee;--warn:#fff7e6;--warnb:#e8a020;--tag:rgba(47,91,234,.10)}
@media (prefers-color-scheme: dark){:root{--bg:#0f1218;--card:#181c25;--text:#e8ebf2;--muted:#9aa3b5;--accent:#6d8dff;--accent2:#9a85ff;--border:#262c3a;--warn:#2a2112;--warnb:#d18b1a;--tag:rgba(109,141,255,.15)}}
*{box-sizing:border-box}
body{margin:0;font-family:system-ui,-apple-system,"Segoe UI",Roboto,sans-serif;background:var(--bg);color:var(--text);line-height:1.5}
header{background:linear-gradient(135deg,var(--accent),var(--accent2));color:#fff;padding:2.2rem 0 2rem}
.wrap{max-width:1140px;margin:0 auto;padding:0 1.5rem}
header h1{margin:0 0 .3rem;font-size:2.1rem;letter-spacing:-.02em}
header p{margin:0;opacity:.9}
.bar{display:flex;flex-wrap:wrap;gap:.6rem;align-items:center;margin-top:1.2rem}
.chip{background:rgba(255,255,255,.18);border-radius:999px;padding:.3rem .8rem;font-size:.9rem}
.btn{margin-left:auto;background:#fff;color:var(--accent);text-decoration:none;font-weight:700;border-radius:9px;padding:.55rem 1.1rem;font-size:.95rem;box-shadow:0 2px 8px rgba(0,0,0,.15);border:0;cursor:pointer;font-family:inherit}
.btn:hover{filter:brightness(.96)}
.btn:disabled{opacity:.6;cursor:default}
#stato{margin-left:0}
main{padding:1rem 0 3rem}
h2.testata{font-size:1.3rem;margin:2.4rem 0 1rem;display:flex;align-items:center;gap:.7rem}
h2.testata::before{content:"";width:6px;height:1.3em;background:var(--accent);border-radius:3px}
h2.testata .chip{background:var(--tag);color:var(--accent);font-size:.8rem}
.grid{display:grid;grid-template-columns:repeat(auto-fill,minmax(300px,1fr));gap:1.2rem}
.card{background:var(--card);border:1px solid var(--border);border-radius:14px;overflow:hidden;display:flex;flex-direction:column;transition:transform .15s,box-shadow .15s}
.card:hover{transform:translateY(-2px);box-shadow:0 8px 22px rgba(0,0,0,.10)}
.thumb{display:block;background:#dfe2ea;aspect-ratio:3/4;overflow:hidden}
.thumb img{width:100%;height:100%;object-fit:cover;object-position:top;display:block;transition:transform .3s}
.thumb:hover img{transform:scale(1.03)}
.body{padding:1rem 1.1rem 1.1rem;display:flex;flex-direction:column;gap:.65rem;flex:1}
.tags{display:flex;flex-wrap:wrap;gap:.35rem}
.tag{font-size:.75rem;font-weight:600;background:var(--tag);color:var(--accent);border-radius:6px;padding:.15rem .5rem}
.sintesi{margin:0;font-size:.93rem}
.rif{margin-top:auto;font-size:.8rem;color:var(--muted);display:flex;justify-content:space-between;align-items:center;gap:.5rem;flex-wrap:wrap;border-top:1px solid var(--border);padding-top:.6rem}
.rif a{color:var(--accent);text-decoration:none;font-weight:600}
.warn{background:var(--warn);border:1px solid var(--warnb);border-radius:12px;padding:1rem 1.2rem;margin-top:2.2rem}
.warn h2{font-size:1.05rem;margin:0 0 .5rem}
.warn ul{margin:0;padding-left:1.2rem}
.empty{text-align:center;color:var(--muted);padding:4rem 0}
footer{color:var(--muted);font-size:.85rem;text-align:center;padding:1.5rem 0 2.5rem}
@media (max-width:640px){.btn{margin-left:0;width:100%;text-align:center}header h1{font-size:1.7rem}.grid{grid-template-columns:1fr}}
"""

# Endpoint del Worker Cloudflare che avvia il workflow (pulsante sempre attivo)
TRIGGER_URL_DEFAULT = "https://rassegna-trigger.matteoartuso2003.workers.dev/"

# Script del pulsante "Aggiorna": chiama il proxy su Altervista (nessun segreto nel browser)
SCRIPT_TRIGGER = """<script>
const URL = __URL__;
const btn = document.getElementById('aggiorna'), stato = document.getElementById('stato');
btn.addEventListener('click', async () => {
  btn.disabled = true; stato.style.display = 'inline-block'; stato.textContent = 'Avvio in corso…';
  try {
    const r = await fetch(URL, {method: 'POST',
      headers: {'Content-Type': 'application/json'},
      body: '{}'});
    const j = await r.json().catch(() => ({}));
    stato.textContent = (r.ok && j.ok) ? 'Aggiornamento avviato: la pagina cambia tra 2-3 minuti'
                                       : 'Errore: ' + (j.error || r.status);
  } catch (e) { stato.textContent = 'Errore di rete'; }
  setTimeout(() => { btn.disabled = false; }, 60000);
});
</script>"""


def esc(s):
    return html.escape(str(s))


def build():
    cfg = load_config()
    work = ROOT / cfg["cartella_lavoro"]
    dati = json.loads((work / "risultati.json").read_text(encoding="utf-8"))

    repo = os.environ.get("GITHUB_REPOSITORY", "")
    link_aggiorna = f"https://github.com/{repo}/actions/workflows/rassegna.yml" if repo else "#"
    run_id = os.environ.get("GITHUB_RUN_NUMBER", "locale")
    sha = os.environ.get("GITHUB_SHA", "")[:7]

    # Pulsante: se è configurato il proxy (TRIGGER_URL) il click avvia il workflow,
    # altrimenti resta il link alla pagina di Actions.
    trigger_url = os.environ.get("TRIGGER_URL", "") or TRIGGER_URL_DEFAULT
    if trigger_url:
        btn_html = ("<button class='btn' id='aggiorna' type='button'>↻ Aggiorna rassegna</button>"
                    "<span id='stato' class='chip' style='display:none'></span>")
        script = SCRIPT_TRIGGER.replace("__URL__", json.dumps(trigger_url))
    else:
        btn_html = f"<a class='btn' href='{esc(link_aggiorna)}' target='_blank' rel='noopener'>↻ Aggiorna rassegna</a>"
        script = ""

    per_testata = {}
    for r in dati["risultati"]:
        per_testata.setdefault(r["testata"], []).append(r)

    n_pagine = len(dati["risultati"])
    n_testate = len(per_testata)
    parole = ", ".join(esc(p) for p in dati["parole_chiave"])
    aggiornato = esc(dati["generato"])

    header = (
        "<header><div class='wrap'>"
        "<h1>Rassegna stampa</h1>"
        f"<p>Aggiornata il {aggiornato}</p>"
        "<div class='bar'>"
        f"<span class='chip'>{n_pagine} pagine</span>"
        f"<span class='chip'>{n_testate} quotidiani</span>"
        f"<span class='chip'>Parole: {parole}</span>"
        f"{btn_html}"
        "</div></div></header>"
    )

    corpo = []
    if not per_testata:
        corpo.append("<p class='empty'>Nessuna pagina pertinente trovata per oggi.</p>")

    for testata in sorted(per_testata, key=norm):
        righe = per_testata[testata]
        corpo.append(
            f"<section><h2 class='testata'>{esc(testata)} <span class='chip'>{len(righe)}</span></h2>"
            "<div class='grid'>"
        )
        for r in sorted(righe, key=lambda x: x["pagina"]):
            tag_arg = "".join(f"<span class='tag'>{esc(a)}</span>" for a in r["argomenti"])
            corpo.append(
                "<article class='card'>"
                f"<a class='thumb' href='{esc(r['immagine'])}' target='_blank'>"
                f"<img src='{esc(r['immagine'])}' loading='lazy' alt='Pagina {r['pagina']}'></a>"
                "<div class='body'>"
                f"<div class='tags'><span class='tag'>Pagina {r['pagina']}</span>{tag_arg}</div>"
                f"<p class='sintesi'>{esc(r['sintesi'])}</p>"
                f"<div class='rif'><span>{esc(r['file'])}</span>"
                f"<a href='{esc(r['link'])}' target='_blank' rel='noopener'>Messaggio originale ↗</a></div>"
                "</div></article>"
            )
        corpo.append("</div></section>")

    avvisi = []
    if dati["non_disponibili"]:
        items = "".join(f"<li>{esc(p)}</li>" for p in dati["non_disponibili"])
        avvisi.append(f"<div class='warn'><h2>Quotidiani non disponibili oggi</h2><ul>{items}</ul></div>")
    if dati["errori"]:
        items = "".join(f"<li>{esc(e['testata'])} ({esc(e['file'])}): {esc(e['errore'])}</li>" for e in dati["errori"])
        avvisi.append(f"<div class='warn'><h2>PDF non leggibili</h2><ul>{items}</ul></div>")
    if dati["senza_testo"]:
        items = "".join(f"<li>{esc(s['testata'])}, pagina {s['pagina']}</li>" for s in dati["senza_testo"])
        avvisi.append(f"<div class='warn'><h2>Pagine senza testo estraibile (possibili scansioni)</h2><ul>{items}</ul></div>")

    footer = ("<footer>Generata automaticamente · ricerca per parola intera nel testo dei PDF, "
              "nessun modello AI · build " + esc(run_id) + " · commit " + esc(sha) + "</footer>")

    page = (
        "<!doctype html><!-- build " + esc(run_id) + " commit " + esc(sha) + " --><html lang='it'><head><meta charset='utf-8'>"
        "<meta name='viewport' content='width=device-width,initial-scale=1'>"
        "<title>Rassegna stampa</title>"
        "<meta name='theme-color' content='#2f5bea'>"
        "<meta name='apple-mobile-web-app-capable' content='yes'>"
        "<meta name='apple-mobile-web-app-title' content='Rassegna'>"
        "<link rel='manifest' href='./manifest.json'>"
        "<link rel='icon' type='image/png' sizes='192x192' href='./icons/icon-192.png'>"
        "<link rel='apple-touch-icon' href='./icons/icon-192.png'>"
        f"<style>{CSS}</style></head><body>"
        f"{header}<main class='wrap'>{''.join(corpo)}{''.join(avvisi)}</main>{footer}"
        f"{script}"
        "<script>if('serviceWorker' in navigator){navigator.serviceWorker.register('./sw.js');}</script>"
        "</body></html>"
    )
    (work / "rassegna.html").write_text(page, encoding="utf-8")

    # PWA: manifest, icone e service worker vanno sia nell'artifact sia nel sito pubblicato
    if (ROOT / "pwa").exists():
        shutil.copytree(ROOT / "pwa", work, dirs_exist_ok=True)

    pubblico = ROOT / cfg.get("cartella_pubblica", "pubblico")
    if pubblico.exists():
        shutil.rmtree(pubblico)
    pubblico.mkdir(parents=True)
    if (ROOT / "pwa").exists():
        shutil.copytree(ROOT / "pwa", pubblico, dirs_exist_ok=True)
    (pubblico / "index.html").write_text(page, encoding="utf-8")
    if (work / "immagini").exists():
        shutil.copytree(work / "immagini", pubblico / "immagini")
    print(f"Rassegna creata: {work / 'rassegna.html'}")
