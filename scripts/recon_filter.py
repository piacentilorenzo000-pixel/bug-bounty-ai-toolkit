import argparse
import re
from pathlib import Path

RULES = [
    (
        "API1_API9_ROUTES",
        "jsrecon",
        45,
        re.IGNORECASE,
        r"""(?:/(?:api|v[0-9]+|graphql|internal|admin|staff|partner|b2b|mobile|legacy)/[A-Za-z0-9_/${}:.?&=-]{2,40}|\b(?:staging|dev-api|sandbox|uat|preprod|swagger|openapi)[A-Za-z0-9.:/_-]{0,40})""",
    ),
    (
        "API3_FIELDS_DTO",
        "jsrecon",
        50,
        re.IGNORECASE,
        r"""(?:\.\.\.[A-Za-z_$][A-Za-z0-9_$]*|["']?\b(?:role|roles|isAdmin|is_admin|isStaff|plan|planId|tier|billingStatus|subscriptionStatus|trialOverride|trialEndsAt|discount|credits|balance|permissions|scopes|ownerId|tenantId|orgId|workspaceId|emailVerified|verified|approved)\b["']?\s*[:=])""",
    ),
    (
        "API5_AUTHZ_WRITE_CORS",
        "jsrecon",
        50,
        re.IGNORECASE,
        r"""(?:\.(?:put|patch|delete)\s*\(|method\s*:\s*["'](?:PUT|PATCH|DELETE)["']|\b(?:isAdmin|isSuperAdmin|canEdit|canDelete|hasRole|hasPermission|featureFlag|featureFlags|impersonate)\b|withCredentials\s*:\s*true|credentials\s*:\s*["']include["']|postMessage\s*\()""",
    ),
    (
        "INFO_DISC_SECRETS",
        "jsrecon",
        40,
        0,  # case-sensitive per ridurre falsi positivi sui prefissi secret
        r"""(?:sourceMappingURL=[^\s"'<>]+|AKIA[0-9A-Z]{16}|ASIA[0-9A-Z]{16}|gh[pousr]_[A-Za-z0-9_]{36,}|glpat-[A-Za-z0-9_-]{20,}|xox[baprs]-[0-9A-Za-z-]{10,}|[sr]k_live_[0-9A-Za-z]{20,}|eyJ[A-Za-z0-9_-]{10,}\.[A-Za-z0-9_-]{10,}\.[A-Za-z0-9_-]{10,}|[a-zA-Z0-9.-]{0,63}(?:s3\.amazonaws\.com|blob\.core\.windows\.net|storage\.googleapis\.com)[A-Za-z0-9./_-]{0,60}|\b(?:10\.\d{1,3}\.\d{1,3}\.\d{1,3}|192\.168\.\d{1,3}\.\d{1,3}|172\.(?:1[6-9]|2\d|3[0-1])\.\d{1,3}\.\d{1,3})\b)""",
    ),
    (
        "BUSL_ECONOMY_LIMITS",
        "bizlogic",
        45,
        re.IGNORECASE,
        r"""(?:/[A-Za-z0-9_/${}-]{0,30}(?:checkout|cart|order|billing|invoice|refund|coupon|promo|voucher|redeem|credit|wallet|transfer|withdraw|deposit|trial|subscription|plan|upgrade|downgrade|invite|referral|approve|confirm|verify|cancel|void|hold|reserve|export)[A-Za-z0-9_/${}:.?&=-]{0,35}|["']?\b(?:unit_?price|price|amount_?due|amount|sub_?total|total(?:_?(?:amount|price))?|discount\w*|coupon\w*|promo\w*|voucher\w*|credits?|balance|wallet|refund\w*|payout|tax(?:_?(?:amount|rate|exempt))?|vat|currency|fee(?:_?amount)?|shipping|qty|quantity|seats?|quota|limit|trial\w*|plan_?id|plan|tier|billing_?cycle)\b["']?\s*[:=])""",
    ),
    (
        "BUSL_WORKFLOW_STATE",
        "bizlogic",
        45,
        0,  # enum in maiuscolo, nomi campo case-insensitive via (?i:...)
        r"""(?:["']?\b(?i:step|stage|phase|status|state|next_?step|current_?step|workflow|is_?paid|is_?approved|is_?verified|email_?verified|approved|paid|verified|completed|finalized|callback_?url|return_?url|redirect_?url|webhook_?url|idempotency[-_]?key|nonce|signature|hmac)\b["']?\s*[:=]|["'](?:DRAFT|PENDING|IN_PROGRESS|APPROVED|REJECTED|PAID|UNPAID|CANCELLED|REFUNDED|VOID|CONFIRMED)["'])""",
    ),
    (
        "BUSL_CLIENT_MATH",
        "bizlogic",
        40,
        0,
        r"""(?:\b(?:Math\.(?:round|floor|ceil|abs|max|min)|parse(?:Int|Float)|Number)\s*\(|\.toFixed\s*\(|\b(?i:unit_?price|price|amount|sub_?total|total|qty|quantity|discount|balance|credits?|seats?|limit|quota)\b\s*(?:[+\-*/]=?|[<>]=?|===?|!==?)\s*[A-Za-z0-9_.\-]+)""",
    ),
    (
        "HTTP_WRITE_HEADERS",
        "bizlogic",
        0,
        re.MULTILINE | re.IGNORECASE,
        r"""^(?:(?:POST|PUT|PATCH|DELETE)\s+\S*(?:checkout|cart|order|billing|invoice|refund|coupon|promo|voucher|redeem|credit|wallet|transfer|withdraw|deposit|trial|subscription|plan|seat|invite|referral|approve|confirm|verify|cancel|void|hold|reserve|export)\S*|(?:Idempotency-Key|X-Forwarded-[A-Za-z-]+|X-Original-URL|X-Rewrite-URL|X-HTTP-Method-Override|Origin|Referer):.*)$""",
    ),
]


def extract_matches(text: str, pattern: re.Pattern, ctx: int, max_items: int, max_len: int):
    seen = set()
    results = []
    for m in pattern.finditer(text):
        start = max(0, m.start() - ctx)
        end = min(len(text), m.end() + ctx)
        snippet = re.sub(r"\s+", " ", text[start:end]).strip()
        if len(snippet) > max_len:
            snippet = snippet[:max_len] + "..."
        if snippet and snippet not in seen:
            seen.add(snippet)
            results.append(snippet)
    return results[:max_items], len(seen)


def main():
    parser = argparse.ArgumentParser(description="Pre-filtro JS/HTTP per jsrecon e bizlogic")
    parser.add_argument("input_file", help="File .js, .json, .txt o export HTTP")
    parser.add_argument("-o", "--out", default="recon_out", help="Cartella di output (default: recon_out)")
    parser.add_argument("--max-per-cat", type=int, default=60, help="Max righe uniche per categoria (default: 60)")
    parser.add_argument("--max-len", type=int, default=200, help="Lunghezza max per riga (default: 200)")
    args = parser.parse_args()

    src = Path(args.input_file)
    if not src.exists():
        raise SystemExit(f"Errore: file non trovato -> {src}")

    text = src.read_text(encoding="utf-8", errors="replace")
    out_dir = Path(args.out)
    out_dir.mkdir(parents=True, exist_ok=True)

    buckets = {
        "jsrecon": [
            f"Analizza questi estratti filtrati da {src.name} (solo pattern recognition, zero invenzioni):"
        ],
        "bizlogic": [
            f"Classifica i pattern di Business Logic in questi estratti da {src.name}.",
            "Nota: integra a mano il contesto (ruolo utente, piano, invariante attesa) se analizzi richieste HTTP.",
        ],
    }

    print(f"\nAnalisi di: {src.name} ({len(text):,} caratteri)\n")
    for name, target, ctx, flags, raw_regex in RULES:
        compiled = re.compile(raw_regex, flags)
        items, total = extract_matches(text, compiled, ctx, args.max_per_cat, args.max_len)
        print(f"  {name:<24} -> {total:4d} unici (salvati: {len(items)}) [{target}]")
        if items:
            buckets[target].append(f"\n### {name} ({len(items)}/{total})")
            buckets[target].extend(f"- {line}" for line in items)

    for target, lines in buckets.items():
        out_path = out_dir / f"report_{target}.txt"
        out_path.write_text("\n".join(lines) + "\n", encoding="utf-8")

    print(f"\nFatto! File pronti in: {out_dir.resolve()}/")
    print("  -> report_jsrecon.txt   (per: ollama run jsrecon)")
    print("  -> report_bizlogic.txt  (per: ollama run bizlogic)\n")


if __name__ == "__main__":
    main()
