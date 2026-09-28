---
name: test-data-synthesis
description: >-
  Generates realistic, schema-conformant test data (IBANs, names, dates,
  amounts, IDs, enums) with provenance and boundary coverage for use inside
  Leg 2 payload bodies of the openai-brd-qa-pipeline. Use when payload_cases
  bodies contain placeholder values, when boundary/edge data is missing, or
  when the user asks to "generate test data", "synthesize payload values",
  "fill realistic data", or "add boundary cases".
---

# Test data synthesis (provenance-tracked)

## When this skill applies

Use inside Leg 2 of [openai-brd-qa-pipeline](../openai-brd-qa-pipeline/SKILL.md) when `payload_cases[].body` needs concrete values that satisfy:

- The OpenAPI schema (types, formats, enums, min/max, length, pattern).
- Business rules from `use_cases[].data_notes` and `extensions_errors`.
- Boundary coverage on each constrained field (min, min-1, max, max+1, empty, null, oversize).

Out of scope: Leg 1 use case authoring, Leg 4 HTTP execution, hand-rolled fixtures inside `tests/`.

## Operating principles

1. **Provenance over plausibility** — Each generated value has a `source` (schema field + constraint or `data_notes` quote). Values without provenance are flagged in `gaps[]`, not invented.
2. **Determinism on demand** — Default to a fixed seed (e.g. `seed=42`) so two runs produce identical data; the agent may switch to random only when the user asks for fuzz coverage.
3. **No real PII or production secrets** — Never copy live customer data; use synthetic generators (Faker patterns, ISO/spec algorithms).
4. **Boundary-first** — For every constrained field referenced by a payload row, emit at least one `valid-boundary` and one `invalid-boundary` candidate.

## Canonical generators (preferred order)

| Field type | Source of truth | Generator pattern |
|------------|-----------------|-------------------|
| IBAN / BIC | ISO 13616 / ISO 9362 | Country prefix + valid checksum (mod-97); never reuse production IBANs |
| Email | RFC 5322 subset | `local+tag@example.test` (use `.test` TLD per RFC 2606) |
| Phone | E.164 | `+<country><subscriber>` with valid country code |
| Currency code | ISO 4217 | Pick from enum in schema; never invent codes |
| Date / datetime | RFC 3339 / `format` keyword | Anchor on `2026-01-01T00:00:00Z` to keep tests reproducible |
| UUID | RFC 4122 | `uuid4()`; record the seed if determinism required |
| Money amount | OpenAPI `minimum`/`maximum` + `multipleOf` | Boundaries: `min`, `min-multipleOf`, `max`, `max+multipleOf`, `0`, negative |
| Free text | `minLength` / `maxLength` / `pattern` | One length-min, one length-max, one length-max+1, one pattern-violating |

If schema lacks a constraint, ask once or mark a `gap`. Do not silently pick a number.

## Workflow inside Leg 2

1. **Read** the `use_cases[]` row and the OpenAPI excerpt for the operation.
2. **Enumerate constrained fields** in the request body (required, type, format, enum, min/max, pattern).
3. **For each `payload_cases[]` row**, set `intent` to one of the seven canonical categories (see vocabulary below) and emit a body whose values satisfy or violate the right constraint:
   - Positive happy path → `intent: valid`, all values inside valid range.
   - Schema negatives → `intent: schema`, flip exactly one constraint (don't stack violations; otherwise the failure cause is ambiguous).
   - Business-rule negatives → `intent: business`, cite the `data_notes` or `extensions_errors` line that justifies the value.
4. **Attach provenance** to a sidecar file at `payloads/provenance/<case_id>.json`. Never embed provenance inside `payload_cases.cases[]` rows or inside the HTTP body sent in Leg 4.

## Intent vocabulary (matches checklist ID-005)

Use only these seven values for `payload_cases[].intent`:

`valid`, `boundary`, `schema`, `business`, `authz`, `idempotency`, `concurrency`

For granularity, set the optional `intent_detail` field. Suggested vocabulary (free-form string, lower_snake_case):

| `intent` | `intent_detail` examples |
|----------|--------------------------|
| `valid` | `happy_path`, `maximal_optionals`, `enum_min`, `enum_max` |
| `boundary` | `min`, `min_minus_one`, `max`, `max_plus_one`, `length_min`, `length_max`, `length_overflow` |
| `schema` | `missing_required`, `null_required`, `unknown_field`, `wrong_type`, `pattern_invalid`, `enum_invalid` |
| `business` | `negative_amount`, `expired_token_window`, `cross_tenant_id` (or any rule cited by `data_notes`) |
| `authz` | `wrong_role`, `missing_scope`, `revoked_token` |
| `idempotency` | `duplicate_key`, `replayed_request` |
| `concurrency` | `stale_etag`, `conflicting_update` |

When in doubt, prefer a coarser `intent` over inventing a new bucket. Add the nuance via `intent_detail`.

### Provenance sidecar shape

For every case row that has non-trivial generated values, write `payloads/provenance/<case_id>.json`:

```json
{
  "case_id": "API-NEG-014",
  "use_case_id": "UC-007",
  "values": {
    "body.amount": {"value_summary": "max+0.01", "source": "OpenAPI: maximum=10000"},
    "body.currency": {"value_summary": "EUR", "source": "OpenAPI enum [USD, EUR, GBP]"},
    "body.beneficiary_iban": {"value_summary": "synthetic DE IBAN", "source": "ISO 13616, seed=42"}
  }
}
```

`value_summary` describes the value without leaking secrets or full PII. The `payload_cases.cases[]` row stays canonical (only the keys allowed by SCH-004 + optional `intent_detail`).

## Anti-patterns

- Hard-coding a single magic value (`"amount": 100`) without recording which constraint it tests.
- Stacking multiple violations in one negative case (makes failure attribution impossible).
- Using real customer IBANs, emails, phone numbers, or names from production data.
- Generating data that violates the schema for a row labelled `intent: valid`.
- Inventing intent values outside the seven categories in checklist ID-005 (use `intent_detail` for nuance instead).
- Embedding provenance inside `payload_cases.cases[]` or the HTTP body; provenance lives only in `payloads/provenance/<case_id>.json`.

## Checklist

- [ ] Every constrained field has at least one valid case and one negative case
- [ ] Each negative case violates exactly one constraint
- [ ] `intent` is one of the seven ID-005 values; nuance lives in `intent_detail`
- [ ] Provenance written to `payloads/provenance/<case_id>.json` (never inline)
- [ ] No production PII, secrets, or live IBANs
- [ ] Seed documented when determinism is required
