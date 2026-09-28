---
name: business-doc-to-web-api-qa
description: >-
  Turns BRDs, PRDs, stories, AC, OpenAPI, or Postman collections into a
  traceable use-case catalog and positive/negative API payload matrix, then
  hands off to an agentic verifier that calls real endpoints. Use for
  document-driven QA, negative-payload design, or end-to-end coverage from
  requirements without authoring a pytest/Playwright suite.
---

# Business document → API QA (agentic)

## When this skill applies

Use when work starts from **business or technical documents** (BRD, PRD, user stories, AC, OpenAPI/Swagger, Postman collections, Confluence exports) and must produce **use cases**, **valid/invalid payloads**, and **evidence from live endpoints** — without standing up a checked-in test suite.

Defer pipeline orchestration, JSON shapes, and leg ↔ Task subagent mapping to [openai-brd-qa-pipeline](../openai-brd-qa-pipeline/SKILL.md). Use [qa-automation-python](../qa-automation-python/SKILL.md) for httpx/OpenAI snippets the agent invokes.

## Operating principles

1. **Document is source of truth** — Every use case and payload row cites a section, story ID, or schema field; flag gaps instead of inventing rules.
2. **Observable outcomes** — API rows specify `expected_status` and (for negatives) `expected_error_shape`. No `200 OK`-only claims.
3. **Separation of concerns** — Use cases describe behavior; payloads encode test data; the endpoint map encodes addresses; the verifier executes. Each step is a separate JSON artifact.
4. **Evidence by case_id** — Every verification result links back to exactly one `case_id` and one `use_case_id`.

## Phase 1: Document analysis → use case catalog

1. Ingest headings, numbered requirements, tables, glossary, NFRs (auth, rate limits, idempotency).
2. Emit the `use_cases` JSON per `openai-brd-qa-pipeline/reference.md` with `id`, `source_ref`, `actor`, `preconditions`, `main_flow`, `extensions_errors`, `channels`, `data_notes`.
3. Mark ambiguous items as `gaps[]` or per-row `assumption` with one default; do not silently invent business rules.

## Phase 2: Valid and invalid payloads

For each API operation (from catalog + OpenAPI when present):

**Valid** — Minimal happy path, maximal allowed fields, boundary values per type (dates, enums, numeric min/max, optional omitted vs present).

**Invalid** — Group by intent:

- Schema violations (wrong type, missing required, unknown read-only fields)
- Business rule violations (negative quantity, expired token, cross-tenant ID)
- AuthZ (wrong role, missing scope)
- Idempotency / concurrency where spec requires it

Emit `payload_cases` per reference: `case_id`, `use_case_id`, `intent`, `method`, `path`, `headers_template`, `body`, `expected_status`, `expected_error_shape`.

## Phase 3: Endpoint resolution

Resolve real URLs **without** scraping pages by default:

1. Read `config/environment_config.py` and `config/environments/*.json` for `base_url` and env keys.
2. Read OpenAPI `servers` + `paths`, or Postman collections, to confirm method/path.
3. Emit `endpoint_map` per reference.

**Fallback only** — If the spec lacks the endpoint AND the user opts in, use Cursor browser MCP (`browser_navigate`, `browser_snapshot`, `browser_network_requests`) just enough to identify method + path, then return to spec-driven verification.

## Phase 4: Agentic verification

1. For each `payload_cases` row, the agent issues a real HTTP request (httpx / requests) using the resolved URL + headers + body, with secrets pulled from environment only.
2. Compare response to `expected_status` and `expected_error_shape`.
3. Append `{case_id, outcome, http_status, evidence_summary, retries}` to a `verification_run` artifact.
4. Bounded retry on network / 5xx only; mismatches are failures with evidence.

No pytest suites, no Playwright sessions, no page objects are required for this flow.

## Deliverables checklist

```
[ ] use_cases JSON (with source refs and gaps)
[ ] payload_cases JSON (positive + negative, linked use_case_id)
[ ] endpoint_map JSON (env + paths aligned to payload_cases)
[ ] verification_run JSON (per-case outcomes + summary)
[ ] Residual risks and assumptions
```

## Anti-patterns

- Inventing payloads or endpoints without document/schema/`endpoint_map` backing.
- Authoring pytest/Playwright code as part of this flow (legacy `tests/`, `pages/` are out of scope).
- Page scraping as the default discovery path.
- Hard-coded production URLs or secrets in any artifact.
- Reusing the same identifier across unrelated cases (breaks traceability).
