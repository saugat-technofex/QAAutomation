# /review — validate the agentic pipeline output

Run **agentic-qa-review** in **Audit** mode against whatever artifacts are available.

Inputs the agent should ask for if missing:

- One or more of: `use_cases`, `payload_cases`, `endpoint_map`, `verification_run` (paste, attach, or path)
- Optional: source document or OpenAPI (for spec-vs-catalog spot checks)
- Optional: explicit "fix" instruction → switches to **Fix** mode (else stays read-only)

Steps:

1. Follow `.cursor/skills/agentic-qa-review/SKILL.md`.
2. Apply each check in `.cursor/skills/agentic-qa-review/checklist.md` and emit a `review_report` JSON in chat.
3. Set `verdict` to `approved`, `approved_with_warnings`, or `changes_required`.
4. If the user opts into Fix mode, modify only the smallest artifact needed, then re-run audit and emit the new report.

Hard rules:

- Do NOT send HTTP requests; this command never re-verifies endpoints.
- Do NOT touch `pages/` or `tests/`.
- Do NOT approve when `verification_run` was expected (a prior `/run` was issued) but is missing.
