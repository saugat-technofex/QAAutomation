---
name: qa-automation-python
description: >-
  Python tooling for the agentic QA loop in this repo: HTTP calls (httpx /
  requests), JSON validation, OpenAI SDK usage, and small CLI helpers an agent
  invokes during BRD → payload → verify runs. Use when the agent needs to
  execute requests, parse responses, or call OpenAI for use cases / payloads
  inside an agentic flow. Pytest and Playwright suites are NOT the default
  path here.
---

# QA automation (Python, agentic-first)

## When this skill applies

Use when the agent needs **ad-hoc Python** to:

- Issue HTTP requests for `payload_cases` rows (Leg 4 verification).
- Validate JSON against `use_cases` / `payload_cases` / `endpoint_map` shapes from [openai-brd-qa-pipeline/reference.md](../openai-brd-qa-pipeline/reference.md).
- Call **OpenAI** to generate use cases or payloads with strict JSON output.

This skill does NOT drive pytest discovery, Playwright sessions, Selenium, or markers. Legacy assets under `pages/` and `tests/` exist but are out of scope for agentic runs.

## Core tools (preferred order)

1. **`httpx`** — Sync or async HTTP, JSON helpers, timeouts; use a `Client(base_url=..., timeout=10)` per env.
2. **`requests`** — Acceptable fallback if already in `requirements.txt`.
3. **`openai`** Python SDK — Structured-output / `response_format` with JSON schema when supported; otherwise prompt for raw JSON and parse defensively.
4. **`python-dotenv` / `os.environ`** — Load env keys at runtime; never log secrets.

## Operating principles

1. **One leg, one purpose** — A single Python invocation should cover one leg (or one slice of Leg 4), then return JSON; the agent reasons between calls.
2. **Strict outputs** — Always demand JSON only from OpenAI; validate; one repair pass on parse error then stop.
3. **Timeouts always** — Every HTTP client must set a connect + read timeout; failure is louder than hanging.
4. **Redaction** — Strip `Authorization`, cookies, PII before logging; keep summaries by `case_id`.
5. **Idempotent helpers** — Prefer pure functions; do not mutate global state across legs.

## Workflow: agentic verification (Leg 4)

1. Load `endpoint_map` and `payload_cases` JSON.
2. For each case, resolve URL = `base_url` + `path`; substitute `{{token}}` and other placeholders from env.
3. Call the endpoint with `method`, `headers_template`, `body`.
4. Compare response: `status_code` vs `expected_status`; for negatives, also check `expected_error_shape`.
5. Append `{case_id, outcome, http_status, evidence_summary, retries}` to `verification_run.results`.
6. One bounded retry on transient classes (network, 5xx) — not on assertion failures.

Templates: [reference.md](reference.md).

## Anti-patterns

- Authoring pytest tests, fixtures, or markers as part of this flow.
- Driving Playwright/Selenium sessions for verification (use HTTP).
- Logging full request/response bodies with secrets.
- Hard-coded URLs; always resolve from env config or `endpoint_map`.
- Inventing endpoints not present in OpenAPI or `endpoint_map`.

## Checklist

- [ ] httpx/requests client uses `base_url` + timeout
- [ ] OpenAI calls demand JSON, validate, single repair pass
- [ ] Each verification result tied to `case_id`
- [ ] No secrets in logs / chat output
- [ ] No new pytest/Playwright code introduced
