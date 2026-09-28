# Python reference (agentic loop)

Snippets the agent can drop into a one-off `python -c` or short script. All examples assume `OPENAI_API_KEY`, `UAT_BASE_URL`, etc. live in `.env` and are loaded into `os.environ`.

## httpx verification helper

```python
import json
import os
from typing import Any
import httpx

def verify_case(case: dict, base_url: str, env_headers: dict) -> dict:
    method = case["method"].upper()
    url = base_url.rstrip("/") + case["path"]
    headers = {**case.get("headers_template", {}), **env_headers}
    body = case.get("body")
    expected_status = case["expected_status"]

    with httpx.Client(timeout=httpx.Timeout(10.0)) as client:
        r = client.request(method, url, headers=headers, json=body)

    outcome = "pass" if r.status_code == expected_status else "fail"
    return {
        "case_id": case["case_id"],
        "outcome": outcome,
        "http_status": r.status_code,
        "evidence_summary": _summary(r, case),
        "retries": 0,
    }

def _summary(resp: httpx.Response, case: dict) -> str:
    expected = case.get("expected_error_shape")
    if expected and resp.headers.get("content-type", "").startswith("application/json"):
        body: Any = resp.json()
        return f"keys={list(body.keys()) if isinstance(body, dict) else type(body).__name__}"
    return f"len={len(resp.content)}"
```

## OpenAI strict-JSON call

```python
import json
import os
from openai import OpenAI

def call_json(system: str, user: str, schema_hint: str) -> dict:
    client = OpenAI()
    resp = client.chat.completions.create(
        model=os.environ.get("OPENAI_MODEL", "gpt-4.1"),
        response_format={"type": "json_object"},
        messages=[
            {"role": "system", "content": system},
            {"role": "user", "content": user + "\n\nSchema hint:\n" + schema_hint},
        ],
        temperature=0,
    )
    return json.loads(resp.choices[0].message.content)
```

## Loading env config

```python
import json
from pathlib import Path
import os
from dotenv import load_dotenv

def load_env(env_name: str) -> dict:
    load_dotenv()
    cfg_path = Path("config/environments") / f"{env_name}.json"
    cfg = json.loads(cfg_path.read_text())
    cfg["base_url"] = os.environ.get("BASE_URL", cfg.get("base_url"))
    return cfg
```

## Verification run shape (returned to chat)

```json
{
  "started_at": "2026-04-24T12:00:00Z",
  "environment": "uat",
  "results": [
    {
      "case_id": "API-NEG-001",
      "outcome": "pass",
      "http_status": 422,
      "evidence_summary": "keys=['errors','request_id']",
      "retries": 0
    }
  ],
  "summary": "1/1 cases pass; no blockers"
}
```

## Failure triage (agentic)

- **Category** — auth / schema mismatch / endpoint missing / env URL / external dep / unexpected 5xx
- **Evidence** — `case_id`, `http_status`, redacted body keys, retry count
- **Action** — fix Leg 1/2/3 input (rerun upstream leg) or escalate to user; do **not** add a pytest test as a workaround.
