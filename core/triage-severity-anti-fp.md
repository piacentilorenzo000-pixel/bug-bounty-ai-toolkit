# VDP Triage, Severity & Anti-False-Positive Filter

Pre-report filter to maximize valid/triaged rate and stay strictly inside safe harbor.

### TRI-01 — Informative / Rejected Noise (Do NOT Report Alone)
Keywords: informative, not applicable, wont fix, false positive, hallucination, jailbreak, self_xss, missing rate limit.
- Generic LLM hallucination, profanity, or wording jailbreak with zero security boundary crossed.
- Bare system prompt leakage without secrets, PII, internal URLs, or exploitable bypass (unless explicitly in scope).
- Client-side UI/price/role edit rejected or recalculated server-side on commit.
- Self-XSS or direct prompt injection isolated to the attacker's own chat (no persistence/sharing/priv-esc).
- Theoretical race conditions, missing rate limits, or missing headers without concrete impact.
- Token-flooding, Denial-of-Wallet, or high-volume stress tests violating safe harbor.

### TRI-02 — Minimum Viable Proof (MVP) per Class
Keywords: poc, proof, evidence, canary, triage, reproduction, sanitized.
- **Cross-tenant / RAG ACL leak:** 2 owned orgs; synthetic `CANARY_<rand>` in Org A private/revoked doc retrieved verbatim by Org B (+ sanitized `doc_id`/citation JSON).
- **Billing / Metering / Tier bypass:** 1 baseline vs 1 mutated request on owned account showing server-persisted discrepancy (seat N+1, paid model accepted, unchanged balance, reduced total).
- **Excessive Agency / Indirect Injection:** untrusted content in owned channel triggers actual server-side tool call on owned record or owned callback listener.
- **Workflow / Post-Approval:** persisted terminal state without mandatory step or after material post-approval `PATCH`.
- **Race Condition:** minimal HTTP/2 burst (5-10 reqs, owned accounts) + `GET` proving persisted over-limit state.
- **Output sink (Markdown exfil / XSS):** hit on tester's own canary listener or benign DOM proof only.

### TRI-03 — High-Payout Conceptual Chains (B2B + AI)
Keywords: chaining, impact escalation, high, critical, business logic, agentic, rag.
- **Indirect Injection -> Excessive Agency:** untrusted ticket/doc causes agent to invoke privileged write/refund/invite/export tool via service account.
- **RAG ACL Desync -> Citation BOLA:** revoked/deleted doc still indexed -> returns `doc_id`/`signed_url` -> raw file download.
- **AI Mass Assignment -> Tier/Guardrail Bypass:** client `model` or `role: "system"` accepted on `/chat` or `/completions`.
- **Post-Approval Mutation -> Maker-Checker Bypass:** approved draft -> `PATCH` amount/recipient -> `execute`.
- **Quota Evasion + API Skew:** `/api/v2/create` blocks at cap -> `/clone`, `/import`, `/restore`, or `/api/v1` succeeds.
- **Unverified SSO / Normalization -> Auto-Join:** colliding email joins org -> inherits workspace + org RAG knowledge base.
