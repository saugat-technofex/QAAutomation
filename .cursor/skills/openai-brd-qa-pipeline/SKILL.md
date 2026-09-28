---
name: openai-brd-qa-pipeline
description: >-
  Turns business documents into structured use cases and positive/negative API
  payload matrices with OpenAI, resolves endpoints from config and contracts,
  then verifies behavior through an agentic loop (plan, tool calls, observe,
  compare to expected outcomes). Aligns legs with Cursor Task subagent types
  (explore, generalPurpose, shell). Use for BRD-driven QA, OpenAI-generated
  cases and payloads, endpoint-backed verification, or Task delegation without
  mandating scraper-style UI maps or checked-in test suites.
---

# OpenAI BRD → use cases → payloads → agentic verification

## When this skill applies

Use when the workflow starts from a **business document** (BRD, PRD, stories, AC, OpenAPI) and must:

1. Produce **use cases** with traceability (OpenAI or in-session JSON).
2. Produce **positive and negative API payloads** (OpenAI from catalog + schema).
3. **Verify** behavior against the **base URL** and **API endpoints** using an **agentic** loop: reason, invoke tools (HTTP client, shell, env-backed URLs, optional MCP), read responses, reconcile with `payload_cases` expectations, iterate or stop with evidence.

Optional later: if the user wants a **persistent runner** in-repo, compose with [automation](../automation/SKILL.md) only when they ask for it.

---

## Alignment with Cursor Task subagents

Cursor does **not** allow registering new `subagent_type` values. Treat the pipeline as **four legs** with strict handoffs; when using **Task**, map each leg to a built-in type.

| Leg | Name | Purpose | Preferred `subagent_type` | Consumes | Produces (contract) |
|-----|------|---------|---------------------------|----------|---------------------|
| **1** | Requirements → use cases | BRD → catalog with source refs; OpenAI emits JSON only | `generalPurpose` | Document + glossary/NFRs | `use_cases` per [reference.md](reference.md) |
| **2** | Payload engineer | Positive/negative matrix per operation; OpenAI from catalog + schema | `generalPurpose` | Leg 1 JSON + OpenAPI/schema excerpt | `payload_cases` per [reference.md](reference.md) |
| **3** | Endpoint mapper | Resolve base URL + method/path from env, document, or OpenAPI | `explore` (read-only config/repo), then `generalPurpose` if updating config artifacts | Leg 2 + `config/environment_config.py` + `config/environments/*.json` | `endpoint_map` per [reference.md](reference.md) |
| **4** | Agentic verifier | Loop: pick case → call endpoint → compare status/body/errors to Leg 2 → log → next case or halt | `generalPurpose` (orchestration) + `shell` (curl/httpx/cli) as needed | Leg 2 + Leg 3 + secrets from `.env` | `verification_run` per [reference.md](reference.md) |
| **R** | Reviewer (audit) | Cross-leg validation: schema, ID alignment, coverage, evidence, policy | `explore` (read-only audit), `generalPurpose` only when fixing | All produced artifacts | `review_report` per [agentic-qa-review/checklist.md](../agentic-qa-review/checklist.md) |

**Hard ordering**

- Do not start Leg 2 until Leg 1 JSON is valid and `UC-*` IDs are stable.
- Do not start Leg 4 until Leg 3 lists every `method`+`path` used in Leg 2 (no invented hosts/paths).
- **ID alignment** — Every `payload_cases[].use_case_id` MUST exist in Leg 1; every row’s path MUST appear in Leg 3 or in the OpenAPI excerpt supplied in Leg 2.

**Agentic loop (Leg 4)**

1. **Plan** — Order cases by dependency (e.g. token before protected routes).
2. **Act** — Issue real HTTP requests (resolved URL + headers/body from matrix); substitute secrets from environment only.
3. **Observe** — Record status, headers (redacted), body snippet or structured parse, latency if useful.
4. **Critique** — Match `expected_status` and `expected_error_shape` (or happy-path body assertions described in the case row).
5. **Iterate** — On mismatch, one controlled retry (data fix, ordering) then mark fail with evidence.

No dependency on browsing “pages” as a primary source of truth: discovery uses **OpenAPI**, **environment JSON**, and **documented paths** unless the user explicitly opts into other MCP tools.

**Single-agent mode** — One chat may run all legs; still emit the same JSON artifacts for traceability.

**Review** — After any leg (or the full run), invoke `/review` or [agentic-qa-review](../agentic-qa-review/SKILL.md) to validate cross-leg consistency before approving.

**Parallelism** — After Leg 1 is frozen, Leg 2 may split by OpenAPI tag; namespace `case_id` (`AUTH-*`, `ORD-*`) before merge.

---

## Operating principles

1. **Document is source of truth** — Every use case and payload cites section, story ID, or schema field; flag gaps instead of inventing rules.
2. **Structured outputs** — JSON with stable IDs; shapes in [reference.md](reference.md).
3. **Secrets** — Never put credentials, tokens, or API keys in prompts, skills, or commits. Use `.env` / CI only; scrub transcripts.
4. **OpenAI** — Demand raw JSON per reference; optional batch script with `OPENAI_API_KEY` from environment only.

---

## Leg 1: Document → use case catalog

1. Ingest: actors, preconditions, main flows, extensions, NFRs (auth, rate limits, idempotency).
2. Emit **use_cases** with: `id`, `source_ref`, `actor`, `preconditions`, `main_flow`, `extensions_errors`, `channels` (e.g. `["api"]`), `data_notes`.
3. OpenAI: return **only** JSON per [reference.md](reference.md); validate; one repair pass on parse errors.
4. Ambiguous items: `gaps[]` or per-row `assumption`.

---

## Leg 2: Positive and negative payloads

From Leg 1 (+ OpenAPI when present):

- **Positive** — Minimal happy path, maximal allowed fields, boundary values per type.
- **Negative** — Schema, business rule, authz, idempotency/concurrency per spec.

Emit **payload_cases**: `case_id`, `use_case_id`, `intent`, `method`, `path`, `headers_template`, `body`, `expected_status`, `expected_error_shape` (optional).

OpenAI: Leg 1 JSON + schema excerpt → JSON only.

---

## Leg 3: Map to URLs and endpoints

1. Base URL and paths from env config, document, or OpenAPI `servers` + `paths`.
2. If paths are still ambiguous, resolve by re-reading the BRD/OpenAPI or asking the user—**do not** treat ad-hoc DOM scraping as the default discovery path.
3. **endpoint_map** lists resolvable base URL (or env key) and each `method`+`path` tied to `use_case_ids` as needed.

---

## Leg 4: Agentic verification

1. Load `.env` / `env.example` patterns for URL and auth placeholders only (no secrets in logs).
2. For each `payload_cases` row (or a user-chosen subset), execute the loop above and append results to **verification_run**.
3. Finish with a short summary: passed/failed case IDs, blockers, assumptions.

---

## Deliverables checklist

```
[ ] Leg 1: use_cases JSON (source refs, gaps/assumptions)
[ ] Leg 2: payload_cases JSON (positive + negative, linked use_case_id)
[ ] Leg 3: endpoint_map JSON (base URL + paths aligned to Leg 2)
[ ] Leg 4: verification_run JSON or equivalent transcript + summary
[ ] Leg R: review_report JSON (verdict approved / approved_with_warnings / changes_required)
[ ] Residual risks
```

---

## Anti-patterns

- Starting Leg 2 or 4 without validated JSON from the prior leg.
- Payloads without document or schema backing.
- Secrets or customer PII in prompts, skills, or committed logs where policy forbids it.
- Marking pass/fail without comparing **status and body/error shape** to Leg 2.
- Reusing the same `case_id` prefix across parallel Task splits without a namespace.
