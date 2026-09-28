# /payload — Leg 2: use_cases → payload_cases JSON

Run the **openai-brd-qa-pipeline** Leg 2 only.

Inputs the agent should ask for if missing:

- The `use_cases` JSON from `/usecase`
- OpenAPI / schema excerpt (paste or path) for the relevant operations

Steps:

1. Follow `.cursor/skills/openai-brd-qa-pipeline/SKILL.md` Leg 2.
2. Generate **positive** (happy path, maximal, boundary) and **negative** (schema, business-rule, authz, idempotency) cases.
3. Output strict JSON per reference (`payload_cases`).
4. Validate: every `use_case_id` exists in Leg 1; `case_id` unique; `intent` classified; `expected_status` set.
5. Return JSON in the chat. Do NOT verify yet.

Out of scope: pytest, Playwright, edits under `pages/` or `tests/`.
