**🇮🇹 Italiano** · [🇬🇧 English](./README.en.md)

# Bug Bounty Local AI Toolkit

Toolkit personale per affiancare la **recon statica su bundle JavaScript** e il **pattern recognition su logiche di business** con modelli **Ollama locali**, mantenendo l'intera analisi sulla propria macchina.

![Ollama](https://img.shields.io/badge/Ollama-Local_LLM-000000?style=flat-square)
![Python](https://img.shields.io/badge/Python-3.x_stdlib-3776AB?style=flat-square&logo=python&logoColor=white)
![OWASP](https://img.shields.io/badge/OWASP-WSTG_%26_API_Top_10-0052CC?style=flat-square)
![GPU](https://img.shields.io/badge/GPU-RTX_4060_8GB-76B900?style=flat-square)
![License](https://img.shields.io/badge/License-MIT-green?style=flat-square)

---

## Struttura

```text
bug-bounty-ai-toolkit/
├── modelfiles/
│   ├── Modelfile-bizlogic       # Pattern recognition Business Logic (WSTG-BUSL / API / CWE)
│   ├── Modelfile-bizlogic-16k   # Variante a contesto esteso (16K)
│   └── Modelfile-jsrecon        # Analisi statica bundle .js e superficie API
├── scripts/
│   └── recon_filter.py          # Pre-filtro regex (solo libreria standard Python)
├── .gitignore                   # Esclude automaticamente file reali, log e segreti
├── LICENSE
├── README.md                    # Documentazione in italiano
└── README.en.md                 # English documentation
```

---

## 1. Setup iniziale (una tantum)

### Clona il repository (WSL)

```bash
git clone [https://github.com/piacentilorenzo000-pixel/bug-bounty-ai-toolkit.git](https://github.com/piacentilorenzo000-pixel/bug-bounty-ai-toolkit.git)
cd bug-bounty-ai-toolkit
```

### Ottimizza Ollama per GPU da 8 GB (Windows `cmd`)

| # | Comando | Cosa fa |
| :-: | :--- | :--- |
| 1 | `setx OLLAMA_FLASH_ATTENTION 1` | Attiva Flash Attention per ridurre il consumo di VRAM |
| 2 | `setx OLLAMA_KV_CACHE_TYPE q8_0` | Comprime la KV cache (dimezza lo spazio del contesto) |
| 3 | `setx OLLAMA_KEEP_ALIVE 30m` | Mantiene il modello in VRAM per 30 minuti tra una query e l'altra |
| 4 | *(Riavvia Ollama dalla tray e apri un nuovo `cmd`)* | Carica le nuove variabili d'ambiente |
| 5 | `echo %OLLAMA_FLASH_ATTENTION% %OLLAMA_KV_CACHE_TYPE% %OLLAMA_KEEP_ALIVE%` | Verifica: deve stampare `1 q8_0 30m` |
| 6 | `ollama pull qwen3.5:9b` | Scarica il modello base |

---

## 2. Compilazione e aggiornamento modelli (Windows)

Dalla cartella del repository (compila `bizlogic` prima di `bizlogic-16k`):

| # | Comando | Cosa fa |
| :-: | :--- | :--- |
| 1 | `ollama create bizlogic -f modelfiles\Modelfile-bizlogic` | Crea o aggiorna il classificatore Business Logic |
| 2 | `ollama create bizlogic-16k -f modelfiles\Modelfile-bizlogic-16k` | Crea la variante con contesto a 16K per flussi lunghi |
| 3 | `ollama create jsrecon -f modelfiles\Modelfile-jsrecon` | Crea o aggiorna l'analista statico per `.js` e OpenAPI |
| 4 | `ollama list` | Conferma che tutti i modelli siano registrati |

> Dopo ogni modifica a un `Modelfile`, va rilanciato il rispettivo `ollama create` per applicarla.

---

## 3. Flusso di lavoro quotidiano

L'approccio è in due tempi: **prima filtri il file in WSL con Python** per eliminare il rumore, **poi analizzi solo gli estratti puliti con Ollama su Windows**.

### Passo A — Pre-filtro in WSL

| # | Comando | Cosa fa |
| :-: | :--- | :--- |
| 1 | `python3 scripts/recon_filter.py --help` | Mostra i flag disponibili dello script |
| 2 | `python3 scripts/recon_filter.py /mnt/c/Users/<nome>/Downloads/file.js` | Estrae segnali da file `.js` o export HTTP in `recon_out/` |
| 3 | `python3 scripts/recon_filter.py file.js --max-per-cat 25` | Riduce il rumore su bundle minificati molto grandi |
| 4 | `cat recon_out/report_jsrecon.txt \| clip.exe` | Copia negli appunti il report per `jsrecon` |
| 5 | `cat recon_out/report_bizlogic.txt \| clip.exe` | Copia negli appunti il report per `bizlogic` |

### Passo B — Analisi con i modelli locali (Windows)

| # | Comando / Azione | Cosa fa |
| :-: | :--- | :--- |
| 1 | `ollama run jsrecon` | Mappa rotte, versioni `v1`/`v2`, DTO, secret reali e falsi positivi |
| 2 | `"""` → Invio → `Ctrl+V` → `"""` → Invio | Incolla snippet multi-riga senza spezzarli |
| 3 | `ollama ps` *(in un'altra scheda)* | Verifica che in `PROCESSOR` compaia `100% GPU` |
| 4 | `Ctrl + D` | Chiude la sessione corrente e torna al terminale |
| 5 | `ollama run bizlogic` | Analizza flussi HTTP (meglio 2–3 step + ruolo + invariante attesa) |
| 6 | `ollama run bizlogic-16k` | Variante per input lunghi (se esce da `100% GPU`, torna a `bizlogic`) |

> **Consiglio pratico:** tieni aperte due schede nel terminale — una per `jsrecon` e una per `bizlogic` — così non devi chiudere e riaprire ogni volta.

---

## 4. Salvare gli aggiornamenti su Git (WSL)

| # | Comando | Cosa fa |
| :-: | :--- | :--- |
| 1 | `git status` | **Check di sicurezza:** controlla che non ci siano `recon_out/` o file reali |
| 2 | `git diff` | Rilegge al volo le modifiche |
| 3 | `git add .` | Aggiunge solo i file ammessi dal `.gitignore` |
| 4 | `git commit -m "chore: update modelfiles and docs"` | Salva lo snapshot in locale |
| 5 | `git push` | Pubblica gli aggiornamenti su GitHub |

---

## Risoluzione rapida dei problemi

* **I comandi `ollama ...` finiscono in chat:** se a sinistra vedi `>>>` o `...` sei ancora dentro il modello. Premi `Ctrl + D` (o chiudi la scheda) finché non riappare `PS C:\...>` o `C:\...>`.
* **Risposta tagliata dopo `...done thinking.`:** il ragionamento interno ha esaurito il tetto token. Imposta `PARAMETER num_predict 4096` nel `Modelfile` e ricompila con `ollama create`.
* **Output lento o su CPU:** verifica `ollama ps`; se parte del modello scivola su RAM, porta `num_ctx` a `8192` o passa una sezione `###` alla volta.
* **L'IA guida, non conferma:** un modello locale velocizza l'individuazione dei pattern, ma non dimostra una vulnerabilità. Verifica sempre endpoint reali e autorizzazione lato server in Burp Repeater.

---

## Uso responsabile

Toolkit destinato esclusivamente a **studio, laboratori e programmi VDP / Bug Bounty autorizzati (in scope)**. Non committare mai in repository pubblici codice scaricato da target reali, richieste/risposte HTTP, cookie, token o report in bozza.
