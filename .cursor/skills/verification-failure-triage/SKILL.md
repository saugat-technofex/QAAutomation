---
name: verification-failure-triage
description: >-
  Reads a verification_run JSON from openai-brd-qa-pipeline Leg 4 and clusters
  failed/error cases by root cause (auth, schema, business rule, env config,
  flaky network, real defect, contract drift) with proposed owner and next
  action. Use after a /run produces failures, when the user asks to "triage
  failures", "explain why cases failed", "group failed cases", or "decide who
  owns this defect".
---

# Verification failure triage

## When this skill applies

Run after [openai-brd-qa-pipeline](../openai-brd-qa-pipeline/SKILL.md) Leg 4 emits a `verification_run` containing any `outcome ∈ {fail, error}`. This skill answers: **why did each case fail, who fixes it, and what's the next action.**

Not a substitute for [agentic-qa-review](../agentic-qa-review/SKILL.md) (which validates JSON shape and ID alignment). Run this skill *after* the review verdict is `approved` or `approved_with_warnings`; otherwise the failures may be artifact bugs, not real defects.

Out of scope: re-executing HTTP calls (use `/run`), editing the OpenAPI (use [openapi-diff-impact](../openapi-diff-impact/SKILL.md)), generating new payloads.

## Inputs

- **required**: `verification_run` JSON.
- **required**: `payload_cases` JSON (to read `expected_status`, `expected_error_shape`, `intent`).
- **recommended**: `endpoint_map` JSON, `use_cases` JSON, OpenAPI excerpt for affected paths.
- **optional**: prior `verification_run` for the same case_ids (regression vs new-failure decision).

## Root-cause taxonomy

Classify every non-pass result into exactly one bucket:

| Bucket | Signature | Owner | Default next action |
|--------|-----------|-------|---------------------|
| `auth` | 401/403 on a case whose `expected_status` is 2xx; missing/expired `Authorization`; scope mismatch | QA / env owner | Refresh token from env, verify scope, re-run single case |
| `env_config` | Connection refused, DNS failure, 5xx with infra error body, base_url resolves to wrong env | DevOps / env owner | Check `config/environments/<env>.json` and `.env`; do not re-run until fixed |
| `schema_drift` | Response shape differs from spec (extra fields, missing fields, type mismatch) on what should be a happy path | Backend + spec owner | Run [openapi-diff-impact](../openapi-diff-impact/SKILL.md) against the latest contract |
| `business_rule` | 4xx returned where positive case expected 2xx; error code matches a documented rule the case did not anticipate | Product / QA author | Re-read `use_cases[].extensions_errors`; either fix the case body or file a use-case gap |
| `test_data` | 422/400 with `expected_error_shape` field list mismatching the response; case body violates a constraint the test did not intend | QA author | Regenerate body via [test-data-synthesis](../test-data-synthesis/SKILL.md); ensure exactly one constraint is flipped per negative |
| `flaky_network` | Transient timeout or 5xx that passes on retry; latency spike with no body change | Infra / no-op | Mark `flaky`, capture pattern, do not block release if rate < threshold |
| `real_defect` | Status and body diverge from spec AND from documented business rules; reproducible | Backend | Open ticket with `case_id`, request, response, expected, actual |
| `unknown` | Insufficient evidence to classify | Triage author | Mark `needs_investigation`, request more data (logs, body snippet, headers) |

## Workflow

1. **Group** results by `(method, path, http_status)` first; many failures from a single endpoint usually share a cause.
2. **Classify** each group using the taxonomy. If a single group spans multiple buckets, split it.
3. **Cross-check** against `payload_cases[].intent`:
   - A `boundary_*` failure that hits the wrong constraint → `test_data`, not `real_defect`.
   - A `schema_*` negative that returns a different error code → likely `schema_drift`, run the diff skill.
4. **Decide repeatability** — if a prior `verification_run` exists, mark each failure as `new`, `regression`, or `chronic`.
5. **Emit** the `triage_report` JSON below. Do not modify `verification_run` or any other artifact.

## Output: `triage_report` JSON

```json
{
  "triaged_at": "2026-04-24T13:00:00Z",
  "verification_run_ref": "verification_runs/2026-04-24T12-00-00Z.json",
  "clusters": [
    {
      "cluster_id": "C-01",
      "root_cause": "auth",
      "owner": "qa",
      "case_ids": ["API-POS-003", "API-POS-004"],
      "endpoint": {"method": "POST", "path": "/api/v1/orders"},
      "evidence": "Both cases returned 401 with body.error='token_expired'; .env API_TOKEN was last refreshed 2026-04-20.",
      "repeatability": "regression",
      "next_action": "Refresh API_TOKEN in CI env; re-run /run --case API-POS-003,API-POS-004."
    },
    {
      "cluster_id": "C-02",
      "root_cause": "schema_drift",
      "owner": "backend",
      "case_ids": ["API-POS-001"],
      "endpoint": {"method": "POST", "path": "/api/v1/orders"},
      "evidence": "Response includes 'fee_breakdown' object not in OpenAPI v1.3 schema.",
      "repeatability": "new",
      "next_action": "Run openapi-diff-impact against current contract; if confirmed additive, update spec; if breaking, re-plan payloads."
    }
  ],
  "summary": {
    "total_failures": 5,
    "by_bucket": {"auth": 2, "schema_drift": 1, "business_rule": 1, "real_defect": 1},
    "blocking_real_defects": 1,
    "release_recommendation": "hold"
  }
}
```

`release_recommendation` is one of `ship`, `ship_with_warnings`, `hold`. Set `hold` whenever any cluster is `real_defect` or `schema_drift` with `repeatability != "flaky"`.

## Operating principles

1. **One bucket per cluster** — Force a decision; `unknown` is allowed but must say what evidence is missing.
2. **Evidence by case_id** — Every cluster cites the `case_id`s that justify it. No "several cases failed" hand-waves.
3. **Read-only** — Never edit `verification_run`, `payload_cases`, or `endpoint_map`. The triage report is the only output.
4. **Bounded suggestions** — `next_action` proposes the next slash command or skill, never executes it.

## Anti-patterns

- Lumping different `(method, path)` pairs into one cluster because they all returned 500.
- Calling everything `real_defect` without checking `test_data` and `schema_drift` first.
- Marking a failure `flaky` without prior-run evidence.
- Re-running `/run` from inside this skill.
- Hiding `auth` failures by silently refreshing tokens mid-triage; surface them so the env owner can fix the source.

## Checklist

- [ ] Every failure assigned exactly one root_cause bucket
- [ ] Each cluster cites case_ids and a concrete evidence snippet (no PII, no full bodies)
- [ ] Repeatability classified using prior verification_run when available
- [ ] release_recommendation set with reason
- [ ] No artifacts modified
