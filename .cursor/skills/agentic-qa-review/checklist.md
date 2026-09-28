# Agentic QA review — checklist (full)

Each row maps to a `checks[].id` in the `review_report`. Use these IDs verbatim in reports so users can grep this file.

## Schema (SCH)

| ID | Rule |
|----|------|
| SCH-001 | `use_cases` is a JSON object with array `use_cases` and optional array `gaps` |
| SCH-002 | Each `use_cases[]` has keys: `id`, `source_ref`, `actor`, `preconditions`, `main_flow`, `extensions_errors`, `channels`, `data_notes` |
| SCH-003 | `payload_cases` is a JSON object with array `cases` |
| SCH-004 | Each `cases[]` has keys: `case_id`, `use_case_id`, `intent`, `method`, `path`, `headers_template`, `body`, `expected_status` (and optional `expected_error_shape`, optional `intent_detail` free-form string for sub-classification) |
| SCH-005 | `endpoint_map` has keys: `environment`, `base_url_source`, `base_url_template`, `endpoints[]` |
| SCH-006 | Each `endpoints[]` has keys: `method`, `path` (and optional `use_case_ids`, `notes`) |
| SCH-007 | `verification_run` has keys: `started_at`, `environment`, `results[]`, `summary` |
| SCH-008 | Each `results[]` has keys: `case_id`, `outcome`, `http_status`, `evidence_summary`, `retries` |

## IDs and linkage (ID)

| ID | Rule |
|----|------|
| ID-001 | All `use_cases[].id` match `^UC-[A-Z0-9-]+$` and are unique |
| ID-002 | Every `payload_cases[].use_case_id` exists in `use_cases` |
| ID-003 | All `payload_cases[].case_id` unique |
| ID-004 | Every `verification_run.results[].case_id` exists in `payload_cases` |
| ID-005 | `payload_cases[].intent` is one of `valid`, `boundary`, `schema`, `business`, `authz`, `idempotency`, `concurrency` |

## Endpoints (EP)

| ID | Rule |
|----|------|
| EP-001 | Every distinct (`method`,`path`) in `payload_cases` appears in `endpoint_map.endpoints` |
| EP-002 | `endpoint_map.environment` matches an existing `config/environments/<env>.json` |
| EP-003 | `base_url_template` references an env key actually defined in `.env` / `env.example` (warn if not) |
| EP-004 | No literal production hosts unless `environment == "prod"` AND opt-in flag is logged |

## Coverage (COV)

| ID | Rule |
|----|------|
| COV-001 | Every API `use_case_id` has at least one `intent == valid` case (warn otherwise) |
| COV-002 | Every API `use_case_id` has at least one negative case (any non-`valid` intent) (warn otherwise) |
| COV-003 | Every `endpoint_map.endpoints[]` is referenced by at least one `payload_cases` row (warn otherwise) |
| COV-004 | `gaps[]` from `use_cases` are surfaced in the report (info) |

## Evidence (EV)

| ID | Rule |
|----|------|
| EV-001 | `outcome` is one of `pass`, `fail`, `error` |
| EV-002 | `outcome == "pass"` requires `http_status == expected_status` from the linked case |
| EV-003 | When linked case has `expected_error_shape`, evidence summary references the same keys |
| EV-004 | `evidence_summary` is non-empty and free of tokens / cookies / full bodies |
| EV-005 | `retries <= 1`; higher counts must include a justification in `summary` |

## Policy (POL)

| ID | Rule |
|----|------|
| POL-001 | No `Authorization` values, cookies, or API keys present in any artifact |
| POL-002 | No PII (email, phone, SSN-like, account numbers) in artifacts unless explicitly required and flagged |
| POL-003 | No edits to files under `pages/` or `tests/` triggered by this flow |
| POL-004 | No new pytest / Playwright code introduced for the agentic run |

## Source refs (SRC)

| ID | Rule |
|----|------|
| SRC-001 | Every `use_cases[]` row has non-empty `source_ref` |
| SRC-002 | Items lacking source must appear in `gaps[]` instead of as full use cases |

## Severity guidance

- **fail** — schema, ID linkage, evidence-vs-expected, policy violations
- **warn** — coverage gaps, missing optional fields, unreferenced endpoints
- **info** — surfaced gaps, environment notes, opt-in records
