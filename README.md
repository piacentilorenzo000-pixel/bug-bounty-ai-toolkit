<div align="center">

# Bug Bounty Local AI Toolkit

**Una pipeline RAG 100% locale per studiare Business Logic, bundle JS e qualità dei report senza mandare nulla su API cloud.**

Gira su una singola **RTX 4060 (8 GB VRAM)** con **Ollama**, **`qwen3.5:9b`** e **Open WebUI**.

![Ollama](https://img.shields.io/badge/Ollama-qwen3.5%3A9b-111827?style=for-the-badge)
![Open WebUI](https://img.shields.io/badge/Open%20WebUI-RAG%20%2B%203%20Profiles-0f766e?style=for-the-badge)
![GPU](https://img.shields.io/badge/VRAM-100%25%20RTX%204060%208GB-166534?style=for-the-badge)
![License](https://img.shields.io/badge/License-MIT-334155?style=for-the-badge)

**Italiano** · [English](README.en.md)

[Pipeline](#come-funziona) · [Profili](#i-3-profili) · [Setup](#setup-rapido) · [Benchmark](#benchmark-reale-rtx-4060) · [Limiti](#onestamente-dove-sbaglia)

</div>

---

## Perché l'ho fatto

Quando studi web e API security su un portatile o un fisso casalingo, ti scontri subito con due problemi: non vuoi incollare dump HTTP o appunti di target in giro sul cloud, e un LLM generico tiende a inventare vulnerabilità inesistenti o gonfiare la severity su falsi positivi da *Informative*.

Questo repo raccoglie la configurazione che uso per risolvere entrambi: **tutto in locale**, contesti puliti separati per fase, un RAG piccolo ma mirato (`vdp-core`) e prompt scritti apposta per **dirmi quando una prova non regge**, invece di assecondarmi.

> [!IMPORTANT]
> **Solo uso autorizzato.** Progetto nato per studio, laboratori legali e programmi VDP/Bug Bounty in scope (rispettando sempre safe harbor, policy del programma ed eventuali requisiti di età o autorizzazione della piattaforma). Non contiene target reali né exploit pronti: `targets/*` è bloccato dal `.gitignore`.

---

## Come funziona

```mermaid
flowchart LR
    A["Bundle JS / OpenAPI<br/>(opz. recon_filter.py)"] --> B["vdp-jsrecon<br/>J1-J8 · ctx 16k"]
    B -->|"Handoff compatto"| C["vdp-bizlogic<br/>C1-C7 · ctx 8k"]
    D[("vdp-core (RAG)<br/>6 schede .md")] -.-> C
    C --> E["Burp Repeater<br/>Verifica manuale"]
    E -->|"Prove osservate"| F["vdp-reporter<br/>Gate anti-N/A · ctx 8k"]
    D -.-> F
```

L'idea è semplice: **l'AI non conferma mai una falla**. Serve a filtrare rumore, trovare invarianti sospette e farti da revisore critico prima di scrivere un report.

### Cosa c'è dentro il repo

| Percorso | Ruolo |
| :--- | :--- |
| `core/` | 6 file `.md` (pattern, checklist pre-invio, dizionario segnali, template report) indicizzati nella knowledge base `vdp-core` |
| `prompts/` | I 3 system prompt puliti: `jsrecon.system.txt`, `bizlogic.system.txt`, `reporter.system.txt` |
| `targets/_template/` | Cartella base vuota (`scope.md`, `recon-endpoints.md`, `flows-notes.md`, `hypotheses.md`) da duplicare in locale per ogni programma |
| `scripts/recon_filter.py` | Pre-filtro regex in solo Python stdlib per snellire bundle `.js` enormi prima di passarli a `vdp-jsrecon` |
| `.gitignore` | Blocca `targets/*` (eccetto `_template/`), `recon_out/`, dump `.har`/`.burp`, DB e screenshot |

---

## I 3 profili

Tutti usano **`qwen3.5:9b`** su Open WebUI. Strumenti integrati (memoria, web search, code interpreter, ecc.) **tutti spenti**: meno token sprecati, zero rischi di mischiare contesti tra sessioni diverse. Restano accesi solo `Visione`, `Caricamento file` e `Citazioni`.

| Profilo | Cosa fa | `num_ctx` | `temp` / `pres_pen` | RAG |
| :--- | :--- | :---: | :---: | :--- |
| **`vdp-jsrecon`** | Analisi statica bundle JS, OpenAPI, GraphQL e segnali AI (`J1–J8`), con filtro falsi positivi (`pk_live_`, env client) e blocco *Handoff* pronto per la fase successiva | `16384` | `0.2` / `0.2` | Nessuno *(tutto il contesto agli snippet)* |
| **`vdp-bizlogic`** | Pattern recognition su HTTP/flussi reali (`C1–C7`: pricing, FSM/workflow, race, multi-tenant, identity, parser/webhook, AI/RAG). Output unico + *Anti-FP* | `8192` | `0.3` / `1.5` | `vdp-core` |
| **`vdp-reporter`** | Gatekeeper anti-`Informative`/`N/A` calibrato su HackerOne. Assegna uno dei 4 verdetti prima di scrivere una sola riga in inglese (`<MISSING_DATA>` invece di inventare) | `8192` | `0.2` / `0.2` | `vdp-core` |

<details>
<summary><b>Parametri avanzati Open WebUI & chunking RAG</b></summary>

* **Comuni a tutti i profili:** `num_predict: 4096` · `top_p: 0.8` · `top_k: 20` · `repeat_last_n: 64` · `repeat_penalty: 1.05` · `Tag di ragionamento: Predefinito`.
* **Nota su `presence_penalty` in `vdp-bizlogic`:** `1.5` è il default Qwen 3.5 ed evita loop nel *thinking*, ma se lo vuoi più rapido o più rigido sui nomi esatti di campi/endpoint scendi a `0.2–0.5`.
* **Knowledge base `vdp-core`:** chunk size `750–900` · overlap `100–150` · top-k `4–6`.
* **Quando usi `vdp-jsrecon`:** se ti serve il dizionario segnali, richiamalo al volo in chat con `#` invece di collegare sempre `vdp-core`.

</details>

---

## Setup rapido

### 1. Clona il repo (WSL)

```bash
git clone [https://github.com/piacentilorenzo000-pixel/bug-bounty-ai-toolkit.git](https://github.com/piacentilorenzo000-pixel/bug-bounty-ai-toolkit.git)
cd bug-bounty-ai-toolkit
```

### 2. Tieni Ollama al 100% su GPU da 8 GB (Windows PowerShell)

Senza queste due variabili, `qwen3.5:9b` con contesto `8192` tende a sbordare in RAM/CPU.

```powershell
[Environment]::SetEnvironmentVariable("OLLAMA_FLASH_ATTENTION", "1", "User")
[Environment]::SetEnvironmentVariable("OLLAMA_KV_CACHE_TYPE", "q8_0", "User")
```

Chiudi completamente Ollama dalla tray bar (*Quit*), riaprilo dal menu Start e scarica il modello:

```powershell
ollama pull qwen3.5:9b
```

### 3. Configura Open WebUI

1. Crea una Knowledge Base chiamata **`vdp-core`** e carica i 6 file `.md` dentro `core/`.
2. In **Workspace → Modelli**, crea `vdp-jsrecon`, `vdp-bizlogic` e `vdp-reporter` usando **`qwen3.5:9b`**, i file dentro `prompts/` e i parametri della tabella sopra.
3. Disattiva tutti gli **Strumenti integrati** (soprattutto *Memoria*).
4. Controlla da una PowerShell con `ollama ps` che la colonna `PROCESSOR` segni **`100% GPU`**.

### 4. Flusso di lavoro tipico

```bash
# 1) Isola lo spazio del target (gitignored in automatico)
cp -r targets/_template targets/<nome-programma>

# 2) Opzionale: pre-filtra un bundle JS grosso in WSL
python3 scripts/recon_filter.py /percorso/bundle.js --max-per-cat 25
```

1. Incolla gli estratti in **`vdp-jsrecon`** → prendi il blocco *Handoff*.
2. Passalo in **`vdp-bizlogic`** con le richieste HTTP reali → scegli le 1–2 ipotesi più sensate.
3. Verifica a mano in **Burp Repeater** (account propri, azioni non distruttive, conferma persistenza via `GET`).
4. Passa solo prove vere a **`vdp-reporter`** per controllare se reggono il triage prima di scrivere.

---

## Benchmark reale (RTX 4060 · 8 GB VRAM)

Testato con **`qwen3.5:9b`** e `vdp-bizlogic` (`num_ctx: 8192`, 32 GB RAM, Windows + Open WebUI locale):

| Configurazione | Processor (`ollama ps`) | Prefill | Generazione | Tempo test (3 richieste HTTP) |
| :--- | :---: | :---: | :---: | :---: |
| Default Ollama | `13% CPU / 87% GPU` | — | *rallentata da spill RAM* | ~60s+ già su prompt brevi |
| **Flash Attention + KV `q8_0`** | **`100% GPU`** | **`~8.736 tok/s`** *(2.931 tok in 0,335s)* | **`36,1 tok/s`** | **~92s** *(3.333 tok: ~54s thinking + ~38s risposta)* |

> [!TIP]
> Il collo di bottiglia dopo l'ottimizzazione non è più la GPU: è quanto a lungo `qwen3.5:9b` si mette a ragionare (*thinking*). Su `36 tok/s`, se abbassi i token pensati o `presence_penalty` le risposte scendono subito verso i 25–35 secondi.

---

## Onestamente: dove sbaglia

Preferisco scriverlo chiaramente invece di fare finta che sia perfetto. Nel test sintetico SaaS multi-tenant (checkout + finalize + copilot RAG + chiave pubblica `pk_live_`):

* **Cosa ha azzeccato:** schema pulito, zero ID di `vdp-core` inventati, ha riconosciuto `discount_pct`, `/finalize` con `status: "approved"`, `org_a` nel path, `document_ids`/`model` e ha correttamente scartato `pk_live_` come chiave pubblica.
* **Cosa si è perso:** la possibile race condition (`C3`) su `credits_added` senza `Idempotency-Key`, i campi `unit_price`/`currency`, e ha valutato un potenziale cross-tenant BOLA come *Medio* quando su un SaaS B2B è quasi sempre più serio.
* **Attrito RAG:** l'embedding leggero di default (`all-MiniLM-L6-v2`) fatica un po' quando mescoli domande in italiano e keyword inglesi; se vedi zero citazioni, richiama `#vdp-core` a mano.
* **Regola d'oro:** un `200 OK` non dimostra niente. Finché non verifichi la persistenza e i ruoli a mano in Burp, resta tutto un'ipotesi.

<details>
<summary><b>Troubleshooting rapido</b></summary>

* **`ollama ps` mostra ancora `% CPU`:** chiudi browser/app Electron pesanti oppure prova `OLLAMA_KV_CACHE_TYPE=q4_0` o abbassa `vdp-jsrecon` da `16384` a `12288` / `8192`.
* **Risposte lente anche a caldo:** guarda l'icona `(i)` sotto il messaggio in Open WebUI. Se `response_token/s` è ok (~35 tok/s) ma ci mette tanto, sono solo tanti token di *thinking*.
* **Non compaiono citazioni RAG:** controlla che `vdp-core` sia collegata al profilo (`vdp-bizlogic` / `vdp-reporter`) e che `Citazioni` sia attivo nelle funzionalità del modello.

</details>

---

<div align="center">

Progetto personale di studio — costruito e mantenuto in locale su hardware consumer.  
**Licenza:** [MIT](LICENSE)

</div>
