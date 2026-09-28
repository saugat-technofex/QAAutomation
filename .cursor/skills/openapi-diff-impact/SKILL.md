---
name: openapi-diff-impact
description: >-
  Compares two OpenAPI versions (or a previous snapshot vs HEAD) and emits an
  impact_report that maps each breaking, behavior, or additive change to the
  use_cases, payload_cases, and endpoint_map rows that must be re-run, repaired,
  or retired. Use when the user asks to "diff openapi", "regression scope after
  spec change", "what to re-run after API update", or when a new contract is
  dropped into the repo.
---

# OpenAPI diff → pipeline impact

## When this skill applies

Trigger after the API contract changes and before re-running [openai-brd-qa-pipeline](../openai-brd-qa-pipeline/SKILL.md) Legs 2–4. This skill answers a single question: **which existing pipeline artifacts are still valid, which are stale, and which payload_cases must be regenerated.**

Out of scope: editing the OpenAPI itself, generating new positive/negative payloads (delegate to [test-data-synthesis](../test-data-synthesis/SKILL.md)), executing HTTP calls (`/run`).

## Inputs

- **old**: previous OpenAPI document (path, URL, or pasted JSON/YAML).
- **new**: current OpenAPI document.
- Existing pipeline artifacts from the prior run: `use_cases`, `payload_cases`, `endpoint_map`, optional `verification_run`.

If `old` is missing, the agent asks for a git ref (`git show HEAD~1:openapi.yaml`) or a snapshot path; if neither is available, it falls back to "treat all paths as new" and warns.

## Change classification

Classify every diff hunk into one of:

| Class | Examples | Default impact |
|-------|----------|----------------|
| **breaking** | path removed, required request field added, response schema field type changed, enum value removed, auth scheme changed | All linked `payload_cases` rows MUST be regenerated; verification_run rows are invalidated |
| **behavior** | `minimum`/`maximum` tightened, `pattern` narrowed, response field becomes nullable, status code remapped | Boundary `payload_cases` rows must be regenerated; happy-path rows re-run |
| **additive** | new optional request field, new path, new enum value, new response field | Existing rows still valid; gap = new path/field has no coverage yet |
| **cosmetic** | description, summary, example only | No re-run required |

Cite the JSON Pointer (`#/paths/~1orders/post/requestBody`) on every classified change so [agentic-qa-review](../agentic-qa-review/SKILL.md) can audit.

## Workflow

1. **Parse** both documents (YAML or JSON). Normalise `$ref` resolution before comparing.
2. **Walk** `paths`, `components.schemas`, `components.securitySchemes`, `servers`. Produce a flat list of changes with JSON Pointers.
3. **Classify** each change per the table above.
4. **Map to artifacts** — for every change at `paths./X.<method>`:
   - List `endpoint_map.endpoints[]` rows where (`method`, `path`) matches.
   - List `payload_cases[]` rows that share that `method`+`path`.
   - List `use_cases[]` rows referenced by those payload rows.
   - List `verification_run.results[]` rows whose `case_id` is now invalidated.
5. **Emit** the `impact_report` JSON below.
6. **Stop.** Do not re-run Legs 2–4 from this skill — output the worklist and let the user invoke `/payload` and `/run`.

## Output: `impact_report` JSON

```json
{
  "diffed_at": "2026-04-24T12:00:00Z",
  "old_source": "openapi/v1.3.yaml",
  "new_source": "openapi/v1.4.yaml",
  "changes": [
    {
      "pointer": "#/paths/~1api~1v1~1orders/post/requestBody/content/application~1json/schema/properties/customer_id",
      "class": "breaking",
      "kind": "required_added",
      "details": "customer_id moved from optional to required"
    }
  ],
  "impact": {
    "endpoints_affected": [
      {"method": "POST", "path": "/api/v1/orders", "change_classes": ["breaking"]}
    ],
    "use_cases_to_review": ["UC-001", "UC-007"],
    "payload_cases_to_regenerate": ["API-POS-001", "API-NEG-014"],
    "payload_cases_still_valid": ["API-NEG-022"],
    "verification_results_invalidated": ["API-POS-001", "API-NEG-014"],
    "new_coverage_gaps": [
      {"method": "GET", "path": "/api/v1/orders/{id}/refunds", "reason": "new path, no payload_cases"}
    ]
  },
  "recommended_next_steps": [
    "Re-run /payload limited to payload_cases_to_regenerate.",
    "Run /usecase only if any breaking change touches business behavior, not just shape.",
    "Re-run /run for the regenerated case_ids."
  ]
}
```

## Operating principles

1. **Read-only on artifacts** — Never edit `use_cases`, `payload_cases`, `endpoint_map`, or `verification_run`. Output the worklist and stop.
2. **Cite JSON Pointers** — Every reported change must carry the `pointer`; vague "schema changed" reports are rejected.
3. **Conservative classification** — When in doubt between breaking and behavior, choose breaking. False positives waste a re-run; false negatives ship a defect.
4. **No hidden re-runs** — This skill never invokes `/payload` or `/run`; it only produces the worklist.

## Anti-patterns

- Marking removed paths or removed enum values as "additive" or "cosmetic".
- Diffing without resolving `$ref`s first (produces false breaks).
- Approving an `impact_report` that says "0 changes" when `verification_run` had failures whose root cause might be a silent contract drift.
- Re-running Leg 4 from inside this skill instead of returning a worklist.

## Checklist

- [ ] Both OpenAPI documents parsed with `$ref`s resolved
- [ ] Every change carries a JSON Pointer and a class
- [ ] Affected `payload_cases` and `verification_run` rows enumerated, not summarised
- [ ] New paths surfaced as coverage gaps
- [ ] Output is JSON; no Legs 2–4 executed inside this skill
