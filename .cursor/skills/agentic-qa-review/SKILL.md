---
name: agentic-qa-review
description: >-
  Reviews and validates artifacts produced by the agentic QA pipeline
  (use_cases, payload_cases, endpoint_map, verification_run). Checks JSON
  shape, cross-leg ID alignment, coverage, evidence quality, and policy
  compliance. Use after /usecase, /payload, /run, or whenever the user asks
  to "review", "validate", "audit", or "QA the QA" of an agentic run.
---

# Agentic QA review (cross-leg validator)

## When this skill applies

Run this skill after any leg (or all legs) of [openai-brd-qa-pipeline](../openai-brd-qa-pipeline/SKILL.md) to:

- Verify JSON shape matches `openai-brd-qa-pipeline/reference.md`.
- Confirm **cross-leg ID alignment** so downstream legs are not running on stale or invented data.
- Check **coverage** (each use case has positive + negative; each endpoint is exercised).
- Spot **policy issues** (secrets, invented URLs, unjustified pass).

## Cursor Task mapping

| Mode | Purpose | Preferred `subagent_type` | Output |
|------|---------|---------------------------|--------|
| **Audit** | Read-only validation; produce a `review_report` | `explore` | `review_report` per [checklist.md](checklist.md) |
| **Fix** | Apply minimal repairs to one leg's artifact and re-run validation | `generalPurpose` | Updated artifact + re-run `review_report` |

Default to **Audit** unless the user says "fix". Never rerun Leg 4 verification from this skill — that belongs to `/run`.

## Inputs

- One or more of: `use_cases`, `payload_cases`, `endpoint_map`, `verification_run` (in chat or by path).
- Optional: source document path / OpenAPI for spec-vs-catalog comparison.

If any artifact is missing, mark its checks `n/a` in the report and tell the user which slash command to run.

## Validation rules (summary; full list in [checklist.md](checklist.md))

1. **Schema** — Each artifact parses as JSON and contains required keys per reference.
2. **IDs**
   - All `use_cases[].id` match `^UC-[A-Z0-9-]+$` and are unique.
   - Every `payload_cases[].use_case_id` exists in `use_cases`.
   - Every `payload_cases[].case_id` is unique.
   - Every `verification_run.results[].case_id` exists in `payload_cases`.
3. **Endpoints**
   - Every distinct (`method`, `path`) in `payload_cases` appears in `endpoint_map.endpoints`, OR the path is justified by an OpenAPI excerpt the agent records.
   - `endpoint_map.environment` resolves to a real `config/environments/<env>.json`.
4. **Coverage**
   - Every API `use_case_id` has at least **one positive** and **one negative** `case` (warn if only one side present).
   - Every endpoint in `endpoint_map` is referenced by at least one `payload_cases` row.
5. **Evidence**
   - Every `verification_run.results` row has `outcome ∈ {pass, fail, error}`, `http_status`, and a non-empty `evidence_summary`.
   - `outcome == "pass"` requires `http_status == expected_status` of the linked case (and matching `expected_error_shape` keys when defined).
6. **Policy**
   - No tokens, cookies, PII, or full bodies in stored artifacts; redaction enforced.
   - No production base URLs in artifacts unless `endpoint_map.environment == "prod"` AND user explicitly opted in.
7. **Source refs**
   - Every `use_cases[]` row has a non-empty `source_ref`. Items without a citation belong in `gaps[]`.

## Output: `review_report` JSON

Always emit the report in chat (and offer to write it under `payloads/reviews/` if the user asks):

```json
{
  "reviewed_at": "2026-04-24T12:30:00Z",
  "artifacts_seen": ["use_cases", "payload_cases", "endpoint_map", "verification_run"],
  "checks": [
    {
      "id": "ID-002-payload-uc-link",
      "status": "fail",
      "leg": 2,
      "details": "case_id API-NEG-007 references unknown use_case_id UC-099",
      "fix_hint": "Either add UC-099 to use_cases.json or relink to an existing UC."
    }
  ],
  "summary": {
    "passed": 18,
    "warned": 2,
    "failed": 1,
    "blocking": 1
  },
  "verdict": "changes_required"
}
```

`verdict` is one of `approved`, `approved_with_warnings`, `changes_required`.

## Operating principles

1. **Read-only by default** — Don't modify `use_cases`, `payload_cases`, `endpoint_map`, or `verification_run` unless the user said "fix".
2. **Cite check IDs** — Every reported issue references a check ID from [checklist.md](checklist.md) so users can search the rule.
3. **No re-verification** — This skill never sends HTTP requests; it only validates the JSON the agent produced.
4. **Out of scope** — `pages/`, `tests/`, pytest/Playwright suites. If a reviewer thinks a checked-in test is needed, raise it as a residual risk, not a fix.

## Anti-patterns

- Approving when `verification_run` is missing for a `/run` request.
- Allowing `outcome == "pass"` without `http_status` matching `expected_status`.
- Marking ID alignment "ok" by spot-checking; always enumerate.
- Editing artifacts in Audit mode.
- Rerunning Leg 4 from inside the reviewer.
