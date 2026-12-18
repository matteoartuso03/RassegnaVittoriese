# Proto – Rassegna stampa (GitHub, aggiornamento manuale)

La rassegna si aggiorna **solo quando lo decidi tu**, con un pulsante. Nessuna esecuzione automatica.
Nessun modello AI: ricerca per parola intera, testo estratto dai PDF.

## Setup (una volta sola)

### 1. Repository
Carica questa cartella su GitHub.

- **Repository pubblico**: GitHub Pages è gratuito, ma la pagina e i suoi contenuti sono visibili a chiunque.
- **Repository privato**: GitHub Pages richiede un piano a pagamento (GitHub Pro o Team). Senza, puoi usare solo l'artifact privato (vedi sotto).

### 2. Sessione Telegram
Sul tuo PC:
```
pip install telethon
python make_session.py
```
Inserisci `api_id` e `api_hash` (da https://my.telegram.org), il numero di telefono e il codice ricevuto. Copia la stringa stampata.

### 3. Secrets
Repository → Settings → Secrets and variables → Actions → **Secrets**:
- `TG_API_ID`, `TG_API_HASH`
- `TG_SESSION_STRING` (equivale a un accesso al tuo account: non condividerla)
- `TG_CHAT` (facoltativo; altrimenti usa il link in `config.json`)

### 4. Attiva GitHub Pages
Repository → Settings → Pages → **Build and deployment → Source: GitHub Actions**.

### 5. Parole e configurazione
Modifica `config.json`: `parola_titolo` (X1), `parole_chiave` (X2, X3…), `quotidiani_attesi`.

## Come aggiornare la rassegna
1. Apri la scheda **Actions** del repository.
2. Nella barra a sinistra scegli **"Aggiorna rassegna stampa"**.
3. Premi **Run workflow**, scegli se aggiornare anche la pagina web (opzione predefinita: sì) e conferma.
4. Al termine:
   - la pagina web è su `https://TUOUTENTE.github.io/NOMEREPO/` (se hai scelto di pubblicarla);
   - i risultati completi sono nell'artifact `rassegna-N` della stessa esecuzione, scaricabile in fondo alla pagina del run (privato, per 30 giorni).

**Scorciatoia:** salva nei preferiti il link `https://github.com/TUOUTENTE/NOMEREPO/actions/workflows/rassegna.yml`: ti porta direttamente al pulsante.

## Avvertenze
- **Diritti d'autore:** le pagine dei quotidiani sono opere protette. Pubblicarle su una pagina pubblica può violare i diritti degli editori. Se vuoi evitarlo, non attivare la pagina web e usa solo l'artifact privato.
- **Pagina sostituita:** ogni aggiornamento sostituisce la pagina precedente: resta visibile solo l'ultima rassegna.
- **Sessione Telegram:** non condividere `TG_SESSION_STRING`.
- Un repository privato ha 2.000 minuti gratuiti al mese: ogni esecuzione ne usa pochi.
