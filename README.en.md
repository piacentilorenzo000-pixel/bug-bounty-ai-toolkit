<div align="center">

# Bug Bounty Local AI Toolkit

**A 100% local RAG pipeline for studying business logic, JS bundles, and report quality without sending anything to cloud APIs.**

Runs on a single **RTX 4060 (8 GB VRAM)** with **Ollama**, **`qwen3.5:9b`**, and **Open WebUI**.

![Ollama](https://img.shields.io/badge/Ollama-qwen3.5%3A9b-111827?style=for-the-badge)
![Open WebUI](https://img.shields.io/badge/Open%20WebUI-RAG%20%2B%203%20Profiles-0f766e?style=for-the-badge)
![GPU](https://img.shields.io/badge/VRAM-100%25%20RTX%204060%208GB-166534?style=for-the-badge)
![License](https://img.shields.io/badge/License-MIT-334155?style=for-the-badge)

[Italiano](README.md) · **English**

[Pipeline](#how-it-works) · [Profiles](#the-3-profiles) · [Setup](#quick-setup) · [Benchmark](#real-benchmark-rtx-4060) · [Limitations](#honestly-where-it-falls-short)

</div>

---

## Why I built this

When you're learning web and API security on consumer hardware, two things get annoying fast: you don't want to paste HTTP dumps or notes into random cloud chats, and generic LLMs love hallucinating fake bugs or hyping up *Informative* noise.

This repo is the setup I use to keep both under control: **fully local**, separated contexts per stage, a small targeted RAG (`vdp-core`), and prompts built to **tell me when a proof is weak** instead of agreeing with me.

> [!IMPORTANT]
> **Authorized use only.** Built for learning, legal labs, and in-scope VDP/Bug Bounty programs (always respecting safe harbor, program rules, and platform eligibility requirements). No real target data or exploits here — `targets/*` is blocked by `.gitignore`.

---

## How it works

```mermaid
flowchart LR
    A["JS Bundle / OpenAPI<br/>(opt. recon_filter.py)"] --> B["vdp-jsrecon<br/>J1-J8 · ctx 16k"]
    B -->|"Compact handoff"| C["vdp-bizlogic<br/>C1-C7 · ctx 8k"]
    D[("vdp-core (RAG)<br/>6 .md notes")] -.-> C
    C --> E["Burp Repeater<br/>Manual verification"]
    E -->|"Observed proof"| F["vdp-reporter<br/>Anti-N/A gate · ctx 8k"]
    D -.-> F
```

Core rule: **the AI never confirms a vulnerability**. It filters noise, highlights broken invariants, and acts as a grumpy triage reviewer before you submit anything.

### Repository layout

| Path | Role |
| :--- | :--- |
| `core/` | 6 `.md` cards (patterns, pre-submit checklist, signal dictionary, report template) indexed in `vdp-core` |
| `prompts/` | System prompts for the 3 profiles: `jsrecon.system.txt`, `bizlogic.system.txt`, `reporter.system.txt` |
| `targets/_template/` | Empty workspace (`scope.md`, `recon-endpoints.md`, `flows-notes.md`, `hypotheses.md`) cloned locally per program |
| `scripts/recon_filter.py` | Pure-stdlib Python regex pre-filter to trim huge `.js` bundles before feeding `vdp-jsrecon` |
| `.gitignore` | Blocks `targets/*` (except `_template/`), `recon_out/`, `.har`/`.burp` dumps, DBs, and screenshots |

---

## The 3 profiles

All three run **`qwen3.5:9b`** in Open WebUI with built-in tools (memory, web search, code interpreter, etc.) **turned off** to save context and prevent cross-session bleed. Only `Vision`, `File upload`, and `Citations` stay enabled.

| Profile | Purpose | `num_ctx` | `temp` / `pres_pen` | RAG |
| :--- | :--- | :---: | :---: | :--- |
| **`vdp-jsrecon`** | Static recon on JS bundles, OpenAPI, GraphQL, and AI endpoints (`J1–J8`), filtering client noise (`pk_live_`, public env keys) with a ready *Handoff* block | `16384` | `0.2` / `0.2` | None *(keeps full ctx for snippets)* |
| **`vdp-bizlogic`** | Pattern recognition on real HTTP/flows (`C1–C7`: pricing, FSM/workflow, race, multi-tenant, identity, parsers/webhooks, AI/RAG). Single format + *Anti-FP* | `8192` | `0.3` / `1.5` | `vdp-core` |
| **`vdp-reporter`** | Anti-`Informative`/`N/A` triage gate aligned with HackerOne standards. Forces 1 of 4 verdicts before drafting (`<MISSING_DATA>` instead of inventing headers) | `8192` | `0.2` / `0.2` | `vdp-core` |

<details>
<summary><b>Full Open WebUI parameters & RAG chunking</b></summary>

* **Shared defaults:** `num_predict: 4096` · `top_p: 0.8` · `top_k: 20` · `repeat_last_n: 64` · `repeat_penalty: 1.05` · `Reasoning tags: Default`.
* **Note on `presence_penalty` in `vdp-bizlogic`:** `1.5` is Qwen 3.5's default and prevents thinking loops; drop to `0.2–0.5` if you want faster runs or stricter repetition of exact field names.
* **`vdp-core` knowledge base:** chunk size `750–900` · overlap `100–150` · top-k `4–6`.
* **Using `vdp-jsrecon`:** call the signal dictionary on demand with `#` instead of permanently attaching `vdp-core`.

</details>

---

## Quick setup

### 1. Clone the repo (WSL)

```bash
git clone [https://github.com/piacentilorenzo000-pixel/bug-bounty-ai-toolkit.git](https://github.com/piacentilorenzo000-pixel/bug-bounty-ai-toolkit.git)
cd bug-bounty-ai-toolkit
```

### 2. Keep Ollama 100% on an 8 GB GPU (Windows PowerShell)

Without these two env vars, `qwen3.5:9b` at `num_ctx: 8192` tends to spill onto RAM/CPU.

```powershell
[Environment]::SetEnvironmentVariable("OLLAMA_FLASH_ATTENTION", "1", "User")
[Environment]::SetEnvironmentVariable("OLLAMA_KV_CACHE_TYPE", "q8_0", "User")
```

Quit Ollama completely from the system tray, relaunch it, and pull the base model:

```powershell
ollama pull qwen3.5:9b
```

### 3. Set up Open WebUI

1. Create a Knowledge Base named **`vdp-core`** and upload the 6 `.md` files from `core/`.
2. Under **Workspace → Models**, create `vdp-jsrecon`, `vdp-bizlogic`, and `vdp-reporter` with **`qwen3.5:9b`**, the prompts from `prompts/`, and the table settings above.
3. Disable all **Built-in tools** (especially *Memory*).
4. Run `ollama ps` and verify `PROCESSOR` reads **`100% GPU`**.

### 4. Typical workflow

```bash
# 1) Create an isolated local folder (automatically gitignored)
cp -r targets/_template targets/<program-name>

# 2) Optional: pre-filter a large JS bundle in WSL
python3 scripts/recon_filter.py /path/to/bundle.js --max-per-cat 25
```

1. Paste snippets into **`vdp-jsrecon`** → grab the *Handoff* block.
2. Feed it to **`vdp-bizlogic`** alongside real HTTP requests → pick 1–2 solid hypotheses.
3. Verify manually in **Burp Repeater** (own test accounts, non-destructive checks, confirm persistence via `GET`).
4. Pass only proven evidence to **`vdp-reporter`** to stress-test triage risk before writing.

---

## Real benchmark (RTX 4060 · 8 GB VRAM)

Tested with **`qwen3.5:9b`** on `vdp-bizlogic` (`num_ctx: 8192`, 32 GB RAM, Windows + local Open WebUI):

| Setup | Processor (`ollama ps`) | Prefill | Generation | Full run (3 HTTP requests) |
| :--- | :---: | :---: | :---: | :---: |
| Ollama default | `13% CPU / 87% GPU` | — | *slowed by RAM spill* | ~60s+ even on short prompts |
| **Flash Attention + KV `q8_0`** | **`100% GPU`** | **`~8,736 tok/s`** *(2,931 tok in 0.335s)* | **`36.1 tok/s`** | **~92s** *(3,333 tok: ~54s thinking + ~38s answer)* |

> [!TIP]
> After the VRAM fix, the GPU isn't the bottleneck anymore — *thinking* length is. At `36 tok/s`, shorter reasoning or a lower `presence_penalty` brings replies down to ~25–35s.

---

## Honestly: where it falls short

Rather than pretending a 9B does magic, here is what happened on a synthetic multi-tenant SaaS test (checkout + finalize + RAG copilot + public `pk_live_` key):

* **What it nailed:** clean formatting, zero hallucinated `vdp-core` IDs, caught `discount_pct`, `/finalize` accepting `status: "approved"`, `org_a` in the path, `document_ids`/`model`, and properly dismissed `pk_live_` as a public key.
* **What it missed:** the potential `C3` race on `credits_added` without `Idempotency-Key`, `unit_price`/`currency`, and it rated a possible cross-tenant BOLA as *Medium* when it's usually much higher in B2B SaaS.
* **RAG friction:** the default lightweight embedding model (`all-MiniLM-L6-v2`) struggles when mixing Italian prompts with English security terms — mention `#vdp-core` directly if citations come back empty.
* **Rule of thumb:** a `200 OK` proves nothing. Until persistence and roles are tested manually in Burp, everything stays a hypothesis.

<details>
<summary><b>Quick troubleshooting</b></summary>

* **`ollama ps` still shows `% CPU`:** close heavy browsers/Electron apps, try `OLLAMA_KV_CACHE_TYPE=q4_0`, or lower `vdp-jsrecon` from `16384` to `12288` / `8192`.
* **Slow even when warm:** click `(i)` below the message in Open WebUI. If `response_token/s` looks normal (~35 tok/s), the delay is just long thinking output.
* **No RAG citations:** double-check `vdp-core` is attached (`vdp-bizlogic` / `vdp-reporter`) and `Citations` is toggled on.

</details>

---

<div align="center">

Personal learning project — built and tuned locally on consumer hardware.  
**License:** [MIT](LICENSE)

</div>
