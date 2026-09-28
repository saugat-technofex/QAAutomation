# Reference: JSON shapes, prompts, handoffs

Replace `{{...}}` placeholders. For long BRDs, chunk by section; merge with stable prefixes (`UC-SEC3-01`); dedupe in a final pass.

## Leg 1 → output: `use_cases` document

Ask OpenAI (or the in-session model) to return **only** JSON (no markdown fences):

```json
{
  "use_cases": [
    {
      "id": "UC-001",
      "source_ref": "BRD §3.2 / Story MF-12",
      "actor": "Registered customer",
      "preconditions": ["Account active", "KYC approved"],
      "main_flow": "Given ... When ... Then ...",
      "extensions_errors": ["Invalid password", "Account locked"],
      "channels": ["api"],
      "data_notes": "Sandbox IBAN from environment doc"
    }
  ],
  "gaps": ["Unclear lockout duration"]
}
```

`channels` lists how verification will run for this story (here, HTTP API only).

## Leg 2 → output: `payload_cases` document

Input must include the **full Leg 1 JSON** plus the smallest OpenAPI/schema excerpt needed per operation.

```json
{
  "cases": [
    {
      "case_id": "API-NEG-001",
      "use_case_id": "UC-001",
      "intent": "schema",
      "intent_detail": "missing_required",
      "method": "POST",
      "path": "/api/v1/orders",
      "headers_template": {
        "Authorization": "Bearer {{token}}",
        "Content-Type": "application/json"
      },
      "body": {"line_items": []},
      "expected_status": 422,
      "expected_error_shape": {"fields": ["customer_id"]}
    }
  ]
}
```

**Rules** — Every `use_case_id` MUST exist in Leg 1. Every `path` SHOULD appear in Leg 3 or in the supplied OpenAPI paths. `intent` MUST be one of the seven values fixed by checklist ID-005 (`valid`, `boundary`, `schema`, `business`, `authz`, `idempotency`, `concurrency`); use the optional `intent_detail` string for sub-classification.

## Leg 3 → output: `endpoint_map` document

Feeds Leg 4 and prevents invented URLs.

```json
{
  "environment": "uat",
  "base_url_source": "config/environments/uat.json field base_url",
  "base_url_template": "{{UAT_BASE_URL}}",
  "endpoints": [
    {
      "method": "POST",
      "path": "/api/v1/orders",
      "use_case_ids": ["UC-001"],
      "notes": "Requires bearer from prior token exchange"
    }
  ]
}
```

## Leg 4 → output: `verification_run` document

Agentic run log: one entry per executed `case_id`.

```json
{
  "started_at": "2026-04-24T12:00:00Z",
  "environment": "uat",
  "results": [
    {
      "case_id": "API-NEG-001",
      "outcome": "pass",
      "http_status": 422,
      "evidence_summary": "Body lists customer_id as missing",
      "retries": 0
    }
  ],
  "summary": "1/1 cases pass; no blockers"
}
```

Redact tokens and PII from any stored transcript; keep summaries factual.

## Handoff checklist (between Task runs)

```
Leg 1 done: [ ] JSON valid  [ ] all UC-* unique  [ ] gaps listed
Leg 2 done: [ ] every use_case_id in Leg 1  [ ] case_id unique  [ ] intents classified
Leg 3 done: [ ] every Leg 2 path in endpoint_map or justified exception
Leg 4 done: [ ] verification_run complete  [ ] outcomes tied to case_id  [ ] no secrets in artifacts
```

## OpenAI API (optional script)

Use the official `openai` package or HTTPS with `OPENAI_API_KEY` from the environment; prefer JSON schema / `response_format` when supported. In CI, log case IDs only; redact bodies.
