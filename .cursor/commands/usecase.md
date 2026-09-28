# /usecase — Leg 1: BRD → use_cases JSON

Run the **openai-brd-qa-pipeline** Leg 1 only.

Inputs the agent should ask for if missing:

- Business document (paste, attach, or path)
- Source identifier (e.g. story ID prefix) for `source_ref`

Steps:

1. Follow `.cursor/skills/openai-brd-qa-pipeline/SKILL.md` Leg 1.
2. Demand strict JSON per `.cursor/skills/openai-brd-qa-pipeline/reference.md` (`use_cases`, `gaps`).
3. Validate: unique `UC-*` IDs; every entry has `source_ref`; flag ambiguous items in `gaps[]`.
4. Return JSON in the chat. Do NOT proceed to payloads or verification.

Out of scope: page recon, pytest, Playwright, edits under `pages/` or `tests/`.
