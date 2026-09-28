# /run — Legs 3 + 4: endpoint_map → agentic verification

Run **openai-brd-qa-pipeline** Legs 3 and 4 against a real environment.

Inputs the agent should ask for if missing:

- The `payload_cases` JSON from `/payload`
- Target environment name (e.g. `uat`) — resolves `config/environments/<env>.json`
- Auth mechanism (e.g. token endpoint, header name) — secrets must come from `.env`

Steps (Leg 3):

1. Build `endpoint_map` per `.cursor/skills/openai-brd-qa-pipeline/reference.md`.
2. Source `base_url` from env config or OpenAPI `servers`. No invented URLs.
3. Verify every `payload_cases.path` is present in `endpoint_map`.

Steps (Leg 4 — agentic loop):

1. For each case_id (auth-bearing cases first when needed):
   - Resolve URL = `base_url` + `path`; substitute headers from env.
   - Call the endpoint via httpx (see `.cursor/skills/qa-automation-python/reference.md`).
   - Compare `status_code` to `expected_status` and (negatives) `expected_error_shape`.
   - Append `{case_id, outcome, http_status, evidence_summary, retries}` to `verification_run.results`.
2. One bounded retry on transient network / 5xx; not on assertion mismatches.
3. Return the `verification_run` JSON + a one-line summary.

Out of scope: authoring pytest/Playwright tests, editing `pages/` or `tests/`. If the user wants a checked-in suite afterwards, treat that as a separate request.
