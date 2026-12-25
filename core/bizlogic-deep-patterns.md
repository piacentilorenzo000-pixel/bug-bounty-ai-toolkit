# Business Logic Deep Patterns — SaaS B2B VDP

Authorized VDP/BBP invariant cards (non-destructive, owned test accounts only). Complements `bizlogic.system.txt` without duplicating it.

### BL-01 — Billing, Pricing, Proration & Multi-Currency
Keywords: billing, price, unit_amount, currency, proration, refund, coupon, discount, tax, invoice, ledger, rounding.
- **Signals:** `amount`, `unit_amount`, `currency`, `discount_code`, `proration_date`, `billing_cycle`, `plan_id`, `invoice_id`, `refund_amount`.
- **Checks:** mid-cycle upgrade/downgrade proration drift; zero-decimal currency mismatch (pay JPY, refund/credit USD); coupon alternation (`A -> B -> A`) and gross-vs-net percentage stacking; per-line rounding drift, negative/zero/fractional qty; payout/credit released before settlement; double refund (`cancel` + `return` or parallel channels).
- **Invariant:** authoritative server catalog computes price/tax/currency atomically; `ledger_sum == settled_payments - refunds`.

### BL-02 — Metering, Quota & Seat Evasion
Keywords: quota, metering, seats, credits, usage, limit, clone, duplicate, import, transfer, soft_delete, archive, restore, bulk.
- **Signals:** `max_seats`, `limit`, `remaining`, `usage_events`, `clone`, `duplicate`, `fork`, `import_template`, `archive`, `restore`, `bulk`.
- **Checks:** limit enforced on `POST /create` only, skipped on `clone`, `duplicate`, `import`, `transfer`, `restore`, or `bulk`; pending invites, guests, API keys, or soft-deleted members excluded from billing while still usable; client-reported usage telemetry; negative decrement on deleting non-existent/already-deleted items.
- **Invariant:** limits enforced atomically at commit time across every create/clone/import/restore/activate path.

### BL-03 — Workflow FSM, Maker-Checker & Guards
Keywords: workflow, fsm, state machine, step, status, draft, submit, approve, finalize, execute, payout, maker_checker, edge_guard.
- **Signals:** `step`, `phase`, `next`, `status`, `state`, `draft_id`, `approved_by`, `review_status`, `confirm`, `finalize`.
- **Checks:** edge guard vs invariant guard (call `S3` directly skipping `S1`/`S2`); post-approval mutation (`draft -> approve -> PATCH amount/recipient/role -> execute`); self-approval or removing second approver post-submit; session-level flags (`verified=true`) reused on a different resource.
- **Invariant:** server verifies `resource.state == expected` on every transition and resets approvals on any material edit.

### BL-04 — Cross-Entity Token, Intent & Purpose Confusion
Keywords: token replay, payment_intent, checkout_session, verification_token, otp, magic_link, nonce, purpose_confusion, domain_separation.
- **Signals:** `intent_id`, `checkout_id`, `verification_token`, `reset_token`, `challenge_id`, `nonce`, `signature`, opaque cookies/blobs.
- **Checks:** intent/receipt issued for cheap item A replayed on expensive item B; OTP/2FA/KYC bound to session instead of `(user_id, action, target, expiry)`; opaque signed/encrypted token from a low-trust feature accepted by a sensitive endpoint lacking `purpose`/`typ`/`aud` check; reusable one-time links/tokens.
- **Invariant:** domain separation (`purpose`, `aud`, `sub`, `tenant_id`, bound resource/amount hash) + atomic single-use invalidation.

### BL-05 — Multi-Tenant Isolation, SSO/SCIM & Impersonation
Keywords: multi_tenant, bola, org_id, tenant_id, workspace_id, nested_bola, sso, saml, scim, auto_join, impersonate, login_as, revoked.
- **Signals:** `tenant_id`, `org_id`, `workspace_id`, `project_id`, `parent_id`, `X-Tenant-Id`, `saml`, `oidc`, `scim`, `login_as`, `impersonate`.
- **Checks:** nested BOLA (parent org checked, child `file`/`comment`/`job`/`webhook`/`invoice` fetched by PK only); `tenant_id` read from header/body instead of signed JWT; linking Org B ID inside Org A object; revoked user keeping valid PAT, API key, refresh token, WebSocket, or signed URL; impersonation token surviving revoke or lacking tenant scope.
- **Invariant:** tenant comes solely from verified principal; queries scope `WHERE id=? AND tenant_id=?`; revocation kills derived credentials.

### BL-06 — Parser Differentials, Numeric Edges, Truncation & Idempotency
Keywords: parser differential, duplicate json, int32, overflow, float, truncation, varchar, idempotency_key, type confusion, fail_open, surface_skew.
- **Signals:** `quantity`, `email`, `Idempotency-Key`, `X-HTTP-Method-Override`, raw JSON, `v1`/`v2`/`legacy`/`mobile` routes.
- **Checks:** `int32` wrap-around via repeated accumulation past per-request cap; `1e-5`, `NaN`, `null`, `""`, `"false"`, arrays triggering `fail-open`; `VARCHAR(N)` silent truncation (`t0` validated != `t1` stored); duplicate JSON keys (`first-wins` vs `last-wins`); proxy/backend mismatch (`..;/`, `%2f`, trailing slash, verb override); `Idempotency-Key` reused across tenants or altered bodies.
- **Invariant:** strict parser rejecting duplicate keys/bad types; canonical normalization; idempotency keyed by `(tenant_id, user_id, route, body_hash)`.

### BL-07 — Async Jobs, Webhooks, Exports & Eventual Consistency
Keywords: async, webhook, hmac, replay, export, job_id, queue, worker, eventual_consistency, callback, signed_url, ssrf.
- **Signals:** `webhook_url`, `callback_url`, `job_id`, `export_id`, `X-Signature`, `timestamp`, `signed_url`, polling routes.
- **Checks:** unsigned webhook, HMAC over parsed JSON instead of raw bytes, missing timestamp/nonce replay protection; stale privilege (job queued before downgrade/revoke runs with old role); `job_id`/`export_id` polling BOLA; blind SSRF via `webhook_url`, `callback_url`, or PDF export URL.
- **Invariant:** raw-byte HMAC + replay window; workers re-verify AuthZ at execution; strict outbound egress allowlist.

### BL-08 — Race Conditions & Concurrency Windows
Keywords: race condition, toctou, cwe-362, limit_overrun, multi_endpoint, partial_construction, single_packet, http2, concurrent.
- **Signals:** read-modify-write endpoints (coupons, credits, wallet, invites, seats, votes, OTP, reset, email verify).
- **Checks:** limit-overrun (single endpoint); multi-endpoint conflict (cart edit + checkout, revoke + admin action, email change + confirm old token, cancel + refund); shared-session temp state collision; partial construction window during init.
- **Invariant & safe test:** DB atomicity (`UNIQUE`, conditional `UPDATE`, `FOR UPDATE`). Owned accounts only, HTTP/2 single-packet **minimal burst (5-10 reqs)**; stop immediately on first repro.

### BL-09 — Identity, Account Linking, Pre-ATO & Ghost Accounts
Keywords: pre_ato, account_linking, email_normalization, unicode, plus_tag, invite_hijack, ghost_account, delete_reregister, domain_claim.
- **Signals:** `email`, `email_verified`, `invite_token`, `oauth`, `provider_id`, `delete_account`, `domain`, `auto_join`.
- **Checks:** OAuth/SSO linking to existing account by unverified email; email collision (`case`, `+tag`, whitespace, Unicode) triggering org auto-join or pre-ATO; invite link accepted by a logged-in account whose email differs from invitee; pending invite surviving email change; delete + re-register reclaiming orphaned tenant IDs/roles/credits.
- **Invariant:** link identities only on verified authoritative issuer claims; bind invites to exact verified email; purge/tombstone deleted identities instead of recycling.
