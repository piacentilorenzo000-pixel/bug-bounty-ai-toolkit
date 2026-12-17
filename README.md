<div align="center">

# Bug Bounty Local AI Toolkit

Toolkit leggero per affiancare la **recon statica su bundle JavaScript** e il **pattern recognition su logiche di business** con modelli **Ollama locali**, tenendo tutti i dati sul tuo PC.

![Ollama](https://img.shields.io/badge/Ollama-Local_LLM-000000?style=flat-square)
![Python](https://img.shields.io/badge/Python-3.x_stdlib-3776AB?style=flat-square&logo=python&logoColor=white)
![OWASP](https://img.shields.io/badge/OWASP-WSTG_%26_API_Top_10-0052CC?style=flat-square)
![GPU](https://img.shields.io/badge/GPU-RTX_4060_8GB-76B900?style=flat-square)
![License](https://img.shields.io/badge/License-MIT-green?style=flat-square)

**Italiano** · [English](./README.en.md)

</div>

## Come funziona

```text
  bundle.js / export HTTP
            │
            ▼   scripts/recon_filter.py (WSL)
  report_jsrecon.txt      report_bizlogic.txt
            │                      │
            ▼                      ▼   Ollama locale (Windows)
         jsrecon                bizlogic
```

| File | Ruolo | Note |
| :--- | :--- | :--- |
| `scripts/recon_filter.py` | Pre-filtro regex per `.js` e log HTTP | Solo libreria standard Python |
| `modelfiles/Modelfile-jsrecon` | Analisi statica bundle JS e superficie API | `API1` / `API3` / `API5` / `API9` + secret |
| `modelfiles/Modelfile-bizlogic` | Pattern recognition Business Logic | `WSTG-BUSL` / CWE / invarianti |
| `modelfiles/Modelfile-bizlogic-16k` | Variante con contesto esteso (16K) | Opzionale, per flussi lunghi |
| `.gitignore` | Protegge da commit accidentali | Esclude `recon_out/`, log, bundle e token |

## 1. Setup iniziale (una tantum)

**Clona il repository (WSL):**

```bash
git clone [https://github.com/piacentilorenzo000-pixel/bug-bounty-ai-toolkit.git](https://github.com/piacentilorenzo000-pixel/bug-bounty-ai-toolkit.git)
cd bug-bounty-ai-toolkit
```

**Ottimizza Ollama per GPU da 8 GB (Windows `cmd`):**

```cmd
setx OLLAMA_FLASH_ATTENTION 1    # Riduce il consumo di VRAM
setx OLLAMA_KV_CACHE_TYPE q8_0   # Dimezza il peso della KV cache
setx OLLAMA_KEEP_ALIVE 30m       # Mantiene il modello carico per 30 min
```

Riavvia Ollama dalla tray, apri un nuovo `cmd`, verifica i valori e scarica il modello base:

```cmd
echo %OLLAMA_FLASH_ATTENTION% %OLLAMA_KV_CACHE_TYPE% %OLLAMA_KEEP_ALIVE%
# Atteso: 1 q8_0 30m

ollama pull qwen3.5:9b
```

**Compila i modelli (Windows `cmd`, dalla root del repo):**

```cmd
ollama create bizlogic -f modelfiles\Modelfile-bizlogic
ollama create jsrecon -f modelfiles\Modelfile-jsrecon

# Opzionale (solo se hai anche Modelfile-bizlogic-16k; va dopo bizlogic)
ollama create bizlogic-16k -f modelfiles\Modelfile-bizlogic-16k

ollama list
```

> Dopo qualsiasi modifica a un `Modelfile`, rilancia il relativo `ollama create` per applicarla.

## 2. Flusso quotidiano

**Passo A — Filtra il file in WSL**

```bash
# Estrae rotte, DTO, calcoli, stati e possibili secret in recon_out/
python3 scripts/recon_filter.py /mnt/c/Users/<nome>/Downloads/file.js

# Variante anti-rumore per bundle minificati molto grandi
python3 scripts/recon_filter.py file.js --max-per-cat 25

# Copia negli appunti di Windows il report pronto da incollare
cat recon_out/report_jsrecon.txt | clip.exe
cat recon_out/report_bizlogic.txt | clip.exe
```

**Passo B — Analizza con Ollama (Windows)**

```cmd
ollama run jsrecon     # Rotte, versioni API, campi sensibili e falsi positivi
ollama run bizlogic    # Flussi HTTP multi-step (passa 2-3 step + ruolo + invariante)
ollama ps              # Da un'altra scheda: controlla che segni 100% GPU
```

Per incollare blocchi multi-riga senza spezzarli usa `"""` → Invio → `Ctrl+V` → `"""` → Invio. Premi **`Ctrl+D`** per uscire (oppure tieni due schede aperte, una per `jsrecon` e una per `bizlogic`).

## 3. Aggiornare il repository (WSL)

```bash
git status                                     # Verifica che non ci siano file reali o recon_out/
git diff                                       # Controlla al volo le modifiche
git add .
git commit -m "chore: update modelfiles and docs"
git push
```

## Risoluzione rapida

* **I comandi `ollama ...` vengono presi come messaggi:** se vedi `>>>` o `...` sei ancora dentro la chat del modello. Premi `Ctrl+D` (o chiudi la scheda) finché non torna `PS C:\...>` o `C:\...>`.
* **Risposta tagliata dopo `...done thinking.`:** alza `PARAMETER num_predict 4096` nel `Modelfile` e ricompila con `ollama create`.
* **Modello lento o su CPU:** controlla `ollama ps`; se esce da `100% GPU`, abbassa `num_ctx` a `8192` o passa una sezione `###` alla volta.
* **L'IA guida, non conferma:** verifica sempre endpoint reali, parametri e controlli lato server manualmente in Burp Repeater.

## Uso responsabile

> Toolkit destinato esclusivamente a **studio, laboratori e programmi VDP / Bug Bounty autorizzati (in scope)**. Non caricare mai in repository pubblici codice scaricato da target reali, richieste/risposte HTTP, cookie, token o report in bozza.
