---
name: env-secret-resolver
description: >-
  Resolves placeholders like {{token}}, {{UAT_BASE_URL}}, and {{API_TOKEN}} in
  payload_cases and endpoint_map by combining config/environments/<env>.json
  with .env / process environment variables, while guaranteeing redaction in
  logs and chat output. Use whenever Leg 4 needs to materialise URLs or
  headers, when the user asks to "resolve env vars", "fill placeholders",
  "load credentials", or "switch environment".
---

# Env + secret resolver

## When this skill applies

Use inside [openai-brd-qa-pipeline](../openai-brd-qa-pipeline/SKILL.md) Legs 3 and 4 (and any helper invoked from [qa-automation-python](../qa-automation-python/SKILL.md)) to convert templated strings into concrete values for HTTP execution — without ever printing a secret.

Out of scope: rotating secrets, writing new env keys to disk, editing `config/environment_config.py`.

## Resolution order (highest wins)

Mirror `EnvironmentConfig._override_with_env_vars` in `config/environment_config.py`:

1. **Process env var** matching the placeholder name (e.g. `API_TOKEN`).
2. **Specific override env var** documented in `env.example` (e.g. `MONEYFEX_UAT_BASE_URL` for the Moneyfex UAT base URL).
3. **Generic override env var** (`BASE_URL`, `API_URL`, `BROWSER`, `HEADLESS`, `TIMEOUT`).
4. **Environment JSON** at `config/environments/<ENV>.json` (`ENV` defaults to `dev`).
5. **Hard fail** with a clear error naming the placeholder, expected env var, and the env JSON path checked. **Never invent a value.**

The active environment is read from `ENV` in `.env` / process env (default `dev`). Valid values for this repo: `dev`, `qa`, `uat`, `prod`.

## Placeholder vocabulary

Keep templates consistent so cross-skill audits work:

| Placeholder | Source preference | Notes |
|-------------|-------------------|-------|
| `{{ENV}}` | `ENV` env var → default `dev` | Used to pick the env JSON |
| `{{BASE_URL}}` | `BASE_URL` → env JSON `app.base_url` | UI / web base URL |
| `{{API_URL}}` | `API_URL` → env JSON `app.api_url` | API base URL; Leg 3 should pin this in `endpoint_map.base_url_template` |
| `{{API_TOKEN}}` or `{{token}}` | `API_TOKEN` env var only | Never read from env JSON; never logged |
| `{{DB_HOST}}`, `{{DB_PORT}}`, `{{DB_NAME}}` | env vars first, then env JSON `database.*` | Used only by db-touching skills, not Leg 4 |
| `{{MONEYFEX_UAT_BASE_URL}}` | dedicated env var → falls back to `BASE_URL` → env JSON | Per `env.example` line 12 |

When a `payload_cases[].headers_template` uses `{{token}}`, treat it as an alias for `{{API_TOKEN}}`.

## Workflow

1. **Locate** every placeholder (`{{X}}`) in the input string set (URLs, headers, body fields).
2. **Resolve** each one through the order above.
3. **Validate**:
   - URLs parse via standard URL parsing and have an `https` scheme unless `ENV == "dev"`.
   - Tokens are non-empty and at least the format the spec expects (prefix, length).
   - No placeholder remains in the output.
4. **Materialise** a resolved value map. Return a `(materialised, redacted_view)` pair where `redacted_view` is what may be logged or shown in chat.
5. **Hand off** the materialised map to the HTTP client; the agent may keep it in memory but MUST NOT serialise it to disk or chat.

## Redaction rules

Apply before any output (chat reply, log line, `verification_run.evidence_summary`, transcript saved on disk):

| Field | Treatment |
|-------|-----------|
| `Authorization` header | Replace value with `***redacted***` |
| `Cookie` / `Set-Cookie` | Replace value with `***redacted***` |
| Any header matching `/^x-.*-(token|key|secret)$/i` | Replace with `***redacted***` |
| Body fields named `password`, `token`, `secret`, `apiKey`, `api_key`, `pin`, `cvv`, `ssn` | Replace value with `***redacted***` |
| Query string keys `token`, `access_token`, `api_key` | Mask value to `***`; keep key for debug |
| Resolved env values | Show env var **name**, never the value (e.g. `"API_TOKEN: <set, length=64>"`) |

If a placeholder cannot be resolved, the error message MUST name the placeholder and the env var keys checked, but MUST NOT print any partial value found.

## Output: redacted resolution log (optional)

When the agent wants to record the resolution step (e.g. inside `verification_run`), use this shape — never the materialised values:

```json
{
  "resolved_at": "2026-04-24T12:05:00Z",
  "environment": "uat",
  "env_json": "config/environments/uat.json",
  "placeholders": [
    {"name": "{{API_URL}}", "source": "env_json:app.api_url", "ok": true},
    {"name": "{{API_TOKEN}}", "source": "env_var:API_TOKEN", "ok": true, "length": 64},
    {"name": "{{MONEYFEX_UAT_BASE_URL}}", "source": "env_var:MONEYFEX_UAT_BASE_URL", "ok": true}
  ],
  "missing": []
}
```

If `missing` is non-empty, Leg 4 must NOT execute any case touching those placeholders.

## Operating principles

1. **No secrets in chat, ever** — Even when the user pastes one, acknowledge by length/prefix only and ask them to put it in `.env` instead.
2. **Fail loud on missing** — A missing placeholder is a hard stop, not a silent empty string.
3. **Env JSON for shape, env vars for secrets** — `config/environments/*.json` is committed; secrets belong only in `.env` (gitignored) or CI secret store.
4. **Production opt-in** — When `ENV == "prod"`, refuse to resolve unless the calling command/skill confirms the user explicitly opted in.

## Anti-patterns

- Logging the resolved value of `{{API_TOKEN}}` even once "for debugging".
- Falling back to a hard-coded default URL when env JSON is missing.
- Writing resolved values into `payload_cases.json`, `endpoint_map.json`, or `verification_run.json` on disk.
- Reading secrets from `config/environments/*.json` (those files are committed; secrets must come from env vars only).
- Treating `{{token}}` and `{{API_TOKEN}}` as different placeholders.

## Checklist

- [ ] `ENV` resolved and `config/environments/<ENV>.json` exists
- [ ] Every placeholder resolved through the documented order; none left over
- [ ] Production refused unless explicitly opted in
- [ ] Redaction applied to all chat / log output
- [ ] Resolved secrets never written to artifacts on disk
