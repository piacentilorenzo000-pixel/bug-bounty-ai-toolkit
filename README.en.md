[🇮🇹 Italiano](./README.md) · **🇬🇧 English**

# Bug Bounty Local AI Toolkit

A lightweight personal toolkit to assist with **static JavaScript bundle recon** and **business logic pattern recognition** using **local Ollama models**, keeping all analysis data strictly on your machine.

![Ollama](https://img.shields.io/badge/Ollama-Local_LLM-000000?style=flat-square)
![Python](https://img.shields.io/badge/Python-3.x_stdlib-3776AB?style=flat-square&logo=python&logoColor=white)
![OWASP](https://img.shields.io/badge/OWASP-WSTG_%26_API_Top_10-0052CC?style=flat-square)
![GPU](https://img.shields.io/badge/GPU-RTX_4060_8GB-76B900?style=flat-square)
![License](https://img.shields.io/badge/License-MIT-green?style=flat-square)

---

## Structure

```text
bug-bounty-ai-toolkit/
├── modelfiles/
│   ├── Modelfile-bizlogic       # Business Logic pattern recognition (WSTG-BUSL / API / CWE)
│   ├── Modelfile-bizlogic-16k   # Extended 16K context variant
│   └── Modelfile-jsrecon        # Static JS bundle & API surface analyst
├── scripts/
│   └── recon_filter.py          # Zero-dependency regex pre-filter (Python stdlib only)
├── .gitignore                   # Blocks accidental commits of real target data
├── LICENSE
├── README.md                    # Documentazione in italiano
└── README.en.md                 # English documentation
```

---

## 1. Initial Setup (One-Time)

### Clone the repository (WSL)

```bash
git clone [https://github.com/piacentilorenzo000-pixel/bug-bounty-ai-toolkit.git](https://github.com/piacentilorenzo000-pixel/bug-bounty-ai-toolkit.git)
cd bug-bounty-ai-toolkit
```

### Tune Ollama for an 8 GB GPU (Windows `cmd`)

| # | Command | Purpose |
| :-: | :--- | :--- |
| 1 | `setx OLLAMA_FLASH_ATTENTION 1` | Enables Flash Attention to reduce VRAM overhead |
| 2 | `setx OLLAMA_KV_CACHE_TYPE q8_0` | Quantizes the KV cache (halves context memory) |
| 3 | `setx OLLAMA_KEEP_ALIVE 30m` | Keeps the model loaded in VRAM for 30 minutes between runs |
| 4 | *(Restart Ollama from the tray & open a new `cmd`)* | Applies the environment variables |
| 5 | `echo %OLLAMA_FLASH_ATTENTION% %OLLAMA_KV_CACHE_TYPE% %OLLAMA_KEEP_ALIVE%` | Check: should print `1 q8_0 30m` |
| 6 | `ollama pull qwen3.5:9b` | Pulls the base model |

---

## 2. Build & Update Models (Windows)

Run from the repository root (build `bizlogic` before `bizlogic-16k`):

| # | Command | Purpose |
| :-: | :--- | :--- |
| 1 | `ollama create bizlogic -f modelfiles\Modelfile-bizlogic` | Creates or rebuilds the Business Logic classifier |
| 2 | `ollama create bizlogic-16k -f modelfiles\Modelfile-bizlogic-16k` | Creates the 16K context variant for longer flows |
| 3 | `ollama create jsrecon -f modelfiles\Modelfile-jsrecon` | Creates or rebuilds the static JS / OpenAPI analyst |
| 4 | `ollama list` | Confirms all models are registered |

> Whenever you modify a `Modelfile`, re-run its `ollama create` command for changes to take effect.

---

## 3. Daily Workflow

The workflow runs in two stages: **filter raw files in WSL with Python first** to strip noise, then **analyze only the clean extracts with Ollama on Windows**.

### Step A — Pre-filter in WSL

| # | Command | Purpose |
| :-: | :--- | :--- |
| 1 | `python3 scripts/recon_filter.py --help` | Displays available script flags |
| 2 | `python3 scripts/recon_filter.py /mnt/c/Users/<user>/Downloads/file.js` | Extracts signals from `.js` bundles or HTTP exports into `recon_out/` |
| 3 | `python3 scripts/recon_filter.py file.js --max-per-cat 25` | Cuts noise on large minified bundles |
| 4 | `cat recon_out/report_jsrecon.txt \| clip.exe` | Copies the `jsrecon` report to the Windows clipboard |
| 5 | `cat recon_out/report_bizlogic.txt \| clip.exe` | Copies the `bizlogic` report to the Windows clipboard |

### Step B — Analyze with Local Models (Windows)

| # | Command / Action | Purpose |
| :-: | :--- | :--- |
| 1 | `ollama run jsrecon` | Maps routes, `v1`/`v2` skew, DTOs, real secrets, and false positives |
| 2 | `"""` → Enter → `Ctrl+V` → `"""` → Enter | Pastes multi-line snippets without splitting them |
| 3 | `ollama ps` *(in a separate tab)* | Verifies `PROCESSOR` shows `100% GPU` |
| 4 | `Ctrl + D` | Exits the current chat cleanly back to the shell |
| 5 | `ollama run bizlogic` | Reviews HTTP flows (best with 2–3 steps + user role + expected invariant) |
| 6 | `ollama run bizlogic-16k` | Variant for longer inputs (drop back to `bizlogic` if offloaded from GPU) |

> **Tip:** keep two terminal tabs open — one for `jsrecon` and one for `bizlogic` — so you don't have to exit and restart between checks.

---

## 4. Pushing Updates to Git (WSL)

| # | Command | Purpose |
| :-: | :--- | :--- |
| 1 | `git status` | **Safety check:** ensure no `recon_out/` or real target files are staged |
| 2 | `git diff` | Quick review of local edits |
| 3 | `git add .` | Stages files allowed by `.gitignore` |
| 4 | `git commit -m "chore: update modelfiles and docs"` | Creates a local snapshot |
| 5 | `git push` | Pushes changes to GitHub |

---

## Quick Troubleshooting

* **`ollama ...` commands get treated as chat:** if your prompt shows `>>>` or `...`, you're still inside the model session. Press `Ctrl + D` (or close the tab) until you see `PS C:\...>` or `C:\...>`.
* **Output stops right after `...done thinking.`:** internal reasoning exhausted the token cap. Set `PARAMETER num_predict 4096` in the `Modelfile` and rebuild with `ollama create`.
* **Slow output or CPU offload:** check `ollama ps`; if layers spill into RAM, lower `num_ctx` to `8192` or paste one `###` section at a time.
* **AI guides, never confirms:** local LLMs speed up pattern spotting, they don't prove vulnerabilities. Always verify real endpoints and server-side authorization manually in Burp Repeater.

---

## Responsible Use

This toolkit is intended strictly for **learning, labs, and authorized VDP / Bug Bounty programs (in scope)**. Never commit real target bundles, HTTP logs, cookies, tokens, or draft reports to a public repository.
