---
name: qa-pipeline-user-manual
description: >-
  Onboarding walkthrough for new QA engineers using the openai-brd-qa-pipeline
  in this repo. Covers prerequisites, the four legs, the four slash commands,
  the four extension skills, recipe workflows, and a troubleshooting FAQ.
  Use when a new QA engineer asks "how do I use this", "where do I start",
  "walk me through the pipeline", "user manual", "tutorial", "onboarding
  guide", or "what command do I run first".
---

# QA Pipeline User Manual (onboarding)

## Who this is for

A QA engineer who is new to this repo and needs to run a document-driven QA pass: take a BRD, OpenAPI, or user story; turn it into structured use cases and payloads; verify behaviour against a real environment; review the result; triage failures.

Not for: building checked-in pytest / Playwright suites (legacy, out of scope), or running anything under `pages/` or `tests/`.

## 30-second mental model

```
BRD / OpenAPI / Story
        │
        ▼
   Leg 1  /usecase   →  use_cases.json        (catalog with source_refs)
        │
        ▼
   Leg 2  /payload   →  payload_cases.json    (positive + negative matrix)
        │
        ▼
   Leg 3  + Leg 4  /run  →  endpoint_map.json + verification_run.json
        │
        ▼
   /review  →  review_report.json    (cross-leg validator)
        │
        ▼ (only if failures)
   verification-failure-triage  →  triage_report.json
```

Four legs, four slash commands, five JSON artifacts. Everything else is policy.

## Prerequisites (do these once)

1. **Environment selected** — set `ENV` in `.env` (one of `dev`, `qa`, `uat`, `prod`). Default is `dev`.
2. **Environment JSON exists** — `config/environments/<ENV>.json` must be present. UAT example: `config/environments/uat.json`.
3. **Secrets populated** — copy `env.example` to `.env` and fill in `API_TOKEN`, `BASE_URL`, `API_URL`, and any service-specific keys (e.g. `MONEYFEX_UAT_BASE_URL`). Never commit `.env`.
4. **Source document available** — a BRD, PRD, story, OpenAPI, or Postman collection. Path on disk or pasted text are both fine.
5. **OpenAPI optional but recommended** — without it, Leg 2 will rely on document text alone and coverage suffers.

If any of the above is missing, stop and fix it before running `/usecase`.

## First-run walkthrough

### Step 1 — `/usecase` (Leg 1)

Input: business document + a `source_ref` prefix (e.g. story ID `MFX-LOGIN`).

Output: `use_cases` JSON per [openai-brd-qa-pipeline/reference.md](../openai-brd-qa-pipeline/reference.md).

Stop conditions:

- Every row has a non-empty `source_ref`.
- All `id` values match `^UC-[A-Z0-9-]+$` and are unique.
- Ambiguous items live in `gaps[]` or per-row `assumption`, not as silent invented behaviour.

Do NOT proceed to `/payload` until the JSON is valid. The reviewer will block you on ID-001.

### Step 2 — `/payload` (Leg 2)

Input: the validated `use_cases` JSON + the smallest OpenAPI / schema excerpt per operation.

Output: `payload_cases` JSON.

Required fields per row: `case_id`, `use_case_id`, `intent`, `method`, `path`, `headers_template`, `body`, `expected_status`. Optional: `expected_error_shape`, `intent_detail`.

**Intent vocabulary (hard rule, ID-005)** — `intent` MUST be one of:

`valid` · `boundary` · `schema` · `business` · `authz` · `idempotency` · `concurrency`

For nuance, set `intent_detail` (free-form lower_snake_case). Examples:

| `intent` | typical `intent_detail` |
|----------|-------------------------|
| `valid` | `happy_path`, `maximal_optionals` |
| `boundary` | `min`, `max_plus_one`, `length_overflow` |
| `schema` | `missing_required`, `wrong_type`, `enum_invalid` |
| `business` | `negative_amount`, `expired_token_window` |
| `authz` | `wrong_role`, `missing_scope`, `revoked_token` |
| `idempotency` | `duplicate_key`, `replayed_request` |
| `concurrency` | `stale_etag`, `conflicting_update` |

If you need realistic IBANs / dates / currency / amounts that respect schema constraints, compose with [test-data-synthesis](../test-data-synthesis/SKILL.md). Provenance for any generated value goes into `payloads/provenance/<case_id>.json`, never inline.

### Step 3 — `/run` (Legs 3 + 4)

Two sub-steps inside one command:

- **Leg 3** resolves base URL and every (`method`, `path`) into `endpoint_map.json`. URLs come from `config/environments/<ENV>.json` and OpenAPI `servers`. **Never invent a host or path.**
- **Leg 4** issues real HTTP requests case-by-case, compares status + body to the case's `expected_status` and `expected_error_shape`, and appends to `verification_run.json`.

Placeholder substitution (`{{API_TOKEN}}`, `{{API_URL}}`, etc.) is delegated to [env-secret-resolver](../env-secret-resolver/SKILL.md). Resolved secrets are never written to artifacts on disk.

Bounded retry on transient classes (network, 5xx) only — not on assertion failures.

### Step 4 — `/review`

Read-only audit. Produces a `review_report.json` per [agentic-qa-review](../agentic-qa-review/SKILL.md) with verdict `approved`, `approved_with_warnings`, or `changes_required`. Every reported issue cites a check ID from [agentic-qa-review/checklist.md](../agentic-qa-review/checklist.md) (e.g. `ID-002`, `EV-002`, `POL-001`).

**Always run `/review` after `/run` before declaring a result.** It's the only thing that catches stale `verification_run` rows, intent-vocab violations, and policy leaks.

## When to invoke each extension skill

| Situation | Skill | Where it fits |
|-----------|-------|---------------|
| Payload bodies are placeholder-filled or boundary cases are missing | [test-data-synthesis](../test-data-synthesis/SKILL.md) | Inside Leg 2 |
| Need to materialise `{{token}}`, `{{API_URL}}`, etc. with redaction | [env-secret-resolver](../env-secret-resolver/SKILL.md) | Leg 3 ↔ Leg 4 boundary |
| API contract changed; want to know what to re-run | [openapi-diff-impact](../openapi-diff-impact/SKILL.md) | Before re-running Legs 2–4 |
| `/run` produced failures and `/review` already returned approved | [verification-failure-triage](../verification-failure-triage/SKILL.md) | After `/review`, before next `/run` |

These are **on-demand**. Do not auto-trigger. Each one is read-only on the four pipeline artifacts.

## Recipe workflows

### Recipe A — Brand new BRD

1. `/usecase <doc> <source_ref>` → validate JSON → fix gaps.
2. `/payload` → compose with `test-data-synthesis` if any field has min/max/pattern/enum constraints.
3. `/run` (the agent uses `env-secret-resolver` automatically inside Leg 3 / 4).
4. `/review` → if `changes_required`, fix the cited issue at the right leg, re-run only the affected leg.
5. Stop.

### Recipe B — API contract changed (new OpenAPI dropped)

1. Run `openapi-diff-impact` with old vs new OpenAPI → get `impact_report.json`.
2. Re-run `/usecase` only if a breaking change touches behaviour, not just shape.
3. Re-run `/payload` limited to `payload_cases_to_regenerate` from the report.
4. Re-run `/run` only for the regenerated `case_id`s plus the new endpoints flagged in `new_coverage_gaps`.
5. `/review`.

### Recipe C — Failures in last `/run`

1. `/review` first; do not triage failures while the artifact set is still failing schema or ID checks.
2. Once `/review` returns approved or approved_with_warnings, run `verification-failure-triage` against the `verification_run.json`.
3. Apply the `next_action` printed by each cluster:
   - `auth` / `env_config` → fix env, re-run only the affected `case_id`s.
   - `schema_drift` → run `openapi-diff-impact`.
   - `test_data` → regenerate body via `test-data-synthesis`, re-run.
   - `business_rule` → re-read `use_cases[].extensions_errors`; either fix the case or file a use-case gap.
   - `real_defect` → open a defect ticket; do NOT mass-mark cases as flaky.
4. Re-run `/run` only for fixed cases.

### Recipe D — Adding a new environment

1. Create `config/environments/<new_env>.json` (use `uat.json` as the template).
2. Add the env keys to `env.example` (URL keys + token keys); never commit secret values.
3. Set `ENV=<new_env>` in your `.env`.
4. `endpoint_map.environment` will pick this up automatically on the next `/run`.

## Hard rules (do not violate)

- Do NOT edit, run, or extend anything under `pages/` or `tests/` for this flow.
- Do NOT introduce pytest, Playwright, or Selenium code as part of this flow.
- Do NOT put `Authorization` values, cookies, API keys, full bodies, or PII into any artifact (`use_cases`, `payload_cases`, `endpoint_map`, `verification_run`, `triage_report`, `impact_report`).
- Do NOT invent endpoints, hosts, or fields. Source of truth is the document, OpenAPI, or env JSON. If absent, mark a gap.
- Do NOT use compound `intent` values like `schema_missing_required`. Use `intent: schema` + `intent_detail: missing_required`.
- Do NOT write resolved secrets into artifacts on disk. Resolution lives in memory; only the redacted shape from [env-secret-resolver](../env-secret-resolver/SKILL.md) is allowed in `verification_run` summaries.
- Do NOT mark a case `pass` unless `http_status == expected_status` from the linked case (and matching `expected_error_shape` keys when defined). EV-002 will catch this.
- Do NOT re-run Leg 4 from inside the reviewer or the triage skill.

## Troubleshooting FAQ

**Q: I get 401 on every case.**
A: This is `auth` per [verification-failure-triage](../verification-failure-triage/SKILL.md). Check `API_TOKEN` in `.env`; verify scope; refresh the token; re-run only the affected `case_id`s.

**Q: Review flagged ID-005.**
A: A `payload_cases[].intent` value is outside the seven canonical categories. Convert to the strict vocabulary and move the nuance to `intent_detail`. See the table in Step 2 above.

**Q: Review flagged EP-001.**
A: A (`method`, `path`) used in `payload_cases` is missing from `endpoint_map.endpoints`. Re-run Leg 3 (it's part of `/run`) or add the path to OpenAPI.

**Q: I have no OpenAPI.**
A: Acceptable but lossy. Leg 2 will lean on `data_notes` from Leg 1 and your hand-curated schema. Coverage of `boundary` / `schema` intents will be lower; flag the gap.

**Q: Where do I put generated test data provenance?**
A: `payloads/provenance/<case_id>.json`. Never inline in `payload_cases.cases[]` and never inside the HTTP body sent in Leg 4.

**Q: My `/run` hangs.**
A: Every HTTP client must set a connect + read timeout per [qa-automation-python](../qa-automation-python/SKILL.md). If it still hangs, check that `endpoint_map.base_url_template` resolves to a reachable host for your `ENV`.

**Q: Can I run this against production?**
A: Only if `ENV == "prod"` AND the user has explicitly opted in (logged opt-in flag). EP-004 enforces this; [env-secret-resolver](../env-secret-resolver/SKILL.md) will refuse otherwise.

**Q: Where do I store reports for the team?**
A: JSON artifacts go on disk wherever the user invokes `/run` from. Per the workspace rule "No md document", do NOT generate freeform `.md` summaries. If a stakeholder needs a readable report, render the JSON in chat or a wiki — not as a committed `.md` file.

## Where each thing lives

| Thing | Path |
|-------|------|
| Skill: master pipeline | `.cursor/skills/openai-brd-qa-pipeline/SKILL.md` |
| Skill: JSON shapes reference | `.cursor/skills/openai-brd-qa-pipeline/reference.md` |
| Skill: doc-driven matrix | `.cursor/skills/business-doc-to-web-api-qa/SKILL.md` |
| Skill: Python helpers | `.cursor/skills/qa-automation-python/SKILL.md` |
| Skill: cross-leg reviewer | `.cursor/skills/agentic-qa-review/SKILL.md` |
| Skill: review checklist (cite IDs from here) | `.cursor/skills/agentic-qa-review/checklist.md` |
| Skill: test data | `.cursor/skills/test-data-synthesis/SKILL.md` |
| Skill: env / secrets | `.cursor/skills/env-secret-resolver/SKILL.md` |
| Skill: OpenAPI diff | `.cursor/skills/openapi-diff-impact/SKILL.md` |
| Skill: failure triage | `.cursor/skills/verification-failure-triage/SKILL.md` |
| Slash commands | `.cursor/commands/{usecase,payload,run,review}.md` |
| Always-on rule | `.cursor/rules/openai-brd-qa-subagent.mdc` |
| Env JSON | `config/environments/<ENV>.json` |
| Env vars / secrets template | `env.example` (copy to `.env`) |

## What this manual deliberately does NOT cover

- Writing pytest tests, Playwright sessions, Selenium scripts.
- Editing files under `pages/` or `tests/`.
- Performance / load testing (out of scope; if asked, file as a separate skill request).
- Manual exploratory testing scripts.

If you find yourself wanting to do any of those, stop and re-read the always-on rule at `.cursor/rules/openai-brd-qa-subagent.mdc` — those are out-of-scope for this flow by design.
