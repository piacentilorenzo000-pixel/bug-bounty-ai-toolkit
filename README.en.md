<div align="center">

# Bug Bounty Local AI Toolkit

A lightweight toolkit to assist with **static JavaScript bundle recon** and **business logic pattern recognition** using **local Ollama models**, keeping all analysis data on your machine.

![Ollama](https://img.shields.io/badge/Ollama-Local_LLM-000000?style=flat-square)
![Python](https://img.shields.io/badge/Python-3.x_stdlib-3776AB?style=flat-square&logo=python&logoColor=white)
![OWASP](https://img.shields.io/badge/OWASP-WSTG_%26_API_Top_10-0052CC?style=flat-square)
![GPU](https://img.shields.io/badge/GPU-RTX_4060_8GB-76B900?style=flat-square)
![License](https://img.shields.io/badge/License-MIT-green?style=flat-square)

[Italiano](./README.md) · **English**

</div>

## How It Works

```text
  bundle.js / HTTP export
            │
            ▼   scripts/recon_filter.py (WSL)
  report_jsrecon.txt      report_bizlogic.txt
            │                      │
            ▼                      ▼   Local Ollama (Windows)
         jsrecon                bizlogic
```

| File | Role | Notes |
| :--- | :--- | :--- |
| `scripts/recon_filter.py` | Regex pre-filter for `.js` & HTTP logs | Python standard library only |
| `modelfiles/Modelfile-jsrecon` | Static JS bundle & API surface analyst | `API1` / `API3` / `API5` / `API9` + secrets |
| `modelfiles/Modelfile-bizlogic` | Business Logic pattern recognition | `WSTG-BUSL` / CWE / invariants |
| `modelfiles/Modelfile-bizlogic-16k` | Extended 16K context variant | Optional, for longer flows |
| `.gitignore` | Guards against accidental leaks | Ignores `recon_out/`, logs, bundles & tokens |

## 1. Initial Setup (One-Time)

**Clone the repository (WSL):**

```bash
git clone [https://github.com/piacentilorenzo000-pixel/bug-bounty-ai-toolkit.git](https://github.com/piacentilorenzo000-pixel/bug-bounty-ai-toolkit.git)
cd bug-bounty-ai-toolkit
```

**Tune Ollama for an 8 GB GPU (Windows `cmd`):**

```cmd
setx OLLAMA_FLASH_ATTENTION 1    # Reduces VRAM overhead
setx OLLAMA_KV_CACHE_TYPE q8_0   # Halves KV cache memory
setx OLLAMA_KEEP_ALIVE 30m       # Keeps the model warm for 30 min
```

Restart Ollama from the tray, open a new `cmd`, verify the variables, and pull the base model:

```cmd
echo %OLLAMA_FLASH_ATTENTION% %OLLAMA_KV_CACHE_TYPE% %OLLAMA_KEEP_ALIVE%
# Expected: 1 q8_0 30m

ollama pull qwen3.5:9b
```

**Build the models (Windows `cmd`, from the repo root):**

```cmd
ollama create bizlogic -f modelfiles\Modelfile-bizlogic
ollama create jsrecon -f modelfiles\Modelfile-jsrecon

# Optional (only if Modelfile-bizlogic-16k is present; run after bizlogic)
ollama create bizlogic-16k -f modelfiles\Modelfile-bizlogic-16k

ollama list
```

> After editing any `Modelfile`, re-run its `ollama create` command for changes to take effect.

## 2. Daily Workflow

**Step A — Pre-filter in WSL**

```bash
# Extracts routes, DTOs, math, states, and potential secrets into recon_out/
python3 scripts/recon_filter.py /mnt/c/Users/<user>/Downloads/file.js

# Anti-noise mode for large minified bundles
python3 scripts/recon_filter.py file.js --max-per-cat 25

# Copy the filtered report to the Windows clipboard
cat recon_out/report_jsrecon.txt | clip.exe
cat recon_out/report_bizlogic.txt | clip.exe
```

**Step B — Analyze with Ollama (Windows)**

```cmd
ollama run jsrecon     # Routes, API versions, sensitive fields & false positives
ollama run bizlogic    # Multi-step HTTP flows (paste 2-3 steps + role + invariant)
ollama ps              # In another tab: confirm PROCESSOR shows 100% GPU
```

To paste multi-line snippets cleanly, wrap them with `"""` → Enter → `Ctrl+V` → `"""` → Enter. Press **`Ctrl+D`** to exit (or keep two tabs open, one for `jsrecon` and one for `bizlogic`).

## 3. Update the Repository (WSL)

```bash
git status                                     # Confirm no real target files or recon_out/
git diff                                       # Quick review of local edits
git add .
git commit -m "chore: update modelfiles and docs"
git push
```

## Quick Troubleshooting

* **`ollama ...` commands get treated as chat:** if the prompt shows `>>>` or `...`, you are still inside the model session. Press `Ctrl+D` (or close the tab) until `PS C:\...>` or `C:\...>` reappears.
* **Output cuts off after `...done thinking.`:** set `PARAMETER num_predict 4096` in the `Modelfile` and rebuild with `ollama create`.
* **Slow output or CPU offload:** check `ollama ps`; if it drops below `100% GPU`, lower `num_ctx` to `8192` or paste one `###` section at a time.
* **AI guides, never confirms:** always verify real endpoints, parameters, and server-side authorization manually in Burp Repeater.

## Responsible Use

> Strictly intended for **learning, labs, and authorized VDP / Bug Bounty programs (in scope)**. Never commit real target bundles, HTTP logs, cookies, tokens, or draft reports to a public repository.
