# JS Bundle, OpenAPI & HTTP Signal Dictionary — VDP

Compact grep/review keyword bank. Never index whole minified `.js` bundles into RAG — extract snippets first.

### SIG-01 — Business Logic, Billing & Multi-Tenant Routes
Keywords: routes, endpoints, billing, admin, org, sso, scim, impersonate, clone, webhook, export.
- **Money/quota:** `/billing`, `/checkout`, `/subscription`, `/proration`, `/invoice`, `/refund`, `/credit`, `/coupon`, `/promo`, `/referral`, `/usage`, `/quota`, `/seats`, `/plan`, `/upgrade`, `/downgrade`.
- **Workflow/trust:** `/draft`, `/submit`, `/approve`, `/reject`, `/finalize`, `/execute`, `/payout`, `/confirm`, `/verify`, `/invite`, `/accept`, `/transfer`, `/merge`, `/clone`, `/duplicate`, `/import`, `/restore`, `/bulk`, `/export`.
- **Identity/tenant:** `/impersonate`, `/login-as`, `/switch-org`, `/assume-role`, `/sso`, `/saml`, `/oidc`, `/scim`, `/domain`, `/api-keys`, `/webhook`, `/callback`, `/internal`, `/legacy`, `/v1/`, `/v2/`.

### SIG-02 — AI, RAG, Agentic & MCP Routes
Keywords: ai routes, copilot, rag, agents, mcp, threads, runs, embeddings, memory, traces.
- **Generation:** `/chat`, `/completions`, `/responses`, `/stream`, `/generate`, `/summarize`, `/ask`, `/copilot`, `/voice`, `/realtime`, `/batch`.
- **Agents/tools:** `/agent`, `/agents`, `/assistant`, `/threads`, `/runs`, `/messages`, `/tools`, `/execute`, `/invoke`, `/action`, `/confirm`, `/mcp`, `/connector`, `/plugin`, `/integration`, `/handoff`.
- **RAG/artifacts:** `/rag`, `/retrieve`, `/search`, `/embeddings`, `/vector`, `/vector-store`, `/knowledge`, `/kb`, `/ingest`, `/sync`, `/documents`, `/memory`, `/prompts`, `/eval`, `/traces`, `/byok`.

### SIG-03 — High-Signal Request / DTO / JSON Fields
Keywords: fields, parameters, dto, mass assignment, bopla, tenant_id, model, system, tool_calls.
- **BizLogic/AuthZ:** `orgId`, `tenantId`, `workspaceId`, `accountId`, `ownerId`, `parentId`, `role`, `permissions`, `scopes`, `isAdmin`, `planId`, `tier`, `billingStatus`, `trialEndsAt`, `trialOverride`, `price`, `unitAmount`, `currency`, `discount`, `tax`, `credits`, `balance`, `quota`, `isPaid`, `verified`, `approved`, `approvedBy`, `status`, `step`, `phase`, `next`, `idempotencyKey`, `callbackUrl`, `webhookUrl`.
- **AI/RAG/Agentic:** `model`, `provider`, `baseUrl`, `apiKey`, `system`, `systemPrompt`, `developer`, `instructions`, `messages`, `role`, `max_tokens`, `reasoning_effort`, `temperature`, `stream`, `tools`, `tool_choice`, `tool_calls`, `function_call`, `namespace`, `collection_id`, `vector_store_id`, `document_ids`, `top_k`, `filter`, `metadata`, `memory_id`, `thread_id`, `run_id`, `assistant_id`, `mcp_server`, `citations`, `sources`, `cache`.

### SIG-04 — Secrets, Config & False Positives
Keywords: secrets, tokens, cors, postmessage, sourcemaps, false positives.
- **High signal (verify server impact):** `AKIA`/`ASIA`, `ghp_`/`gho_`/`ghs_`, `glpat-`, `xox[baprs]-`, `sk_live_`/`rk_live_`, LLM keys (`sk-`, unrestricted `AIza`), non-public JWT `eyJ...`, `sourceMappingURL`, internal hosts (`10.x`, `192.168.x`, `172.16-31.x`, `staging`/`uat`/`internal`), `withCredentials: true`, `postMessage`/`addEventListener("message")`, dynamic `baseURL`.
- **Usually public / FP:** `pk_live_`, `pk_test_`, Sentry DSN, restricted Firebase/Maps client keys, mock/placeholder strings, non-secret public prompt templates.
