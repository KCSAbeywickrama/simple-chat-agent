# Simple Chat Agent

A minimal `chat-api` agent for testing WSO2 Agent Manager. It exposes the standard
chat contract — `POST /chat` on port `8000` — and answers with a single LLM call.

## Contract

Request:

```json
{ "message": "Hello, who are you?", "session_id": "session_abc123", "context": {} }
```

Response:

```json
{ "response": "I'm a simple test assistant. How can I help?" }
```

There is also a `GET /healthz` liveness endpoint.

## Run locally

```bash
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env   # then set OPENAI_API_KEY
python -m uvicorn app:app --host 0.0.0.0 --port 8000
```

Smoke test:

```bash
curl -s localhost:8000/chat \
  -H 'content-type: application/json' \
  -d '{"message":"hi","session_id":"s1","context":{}}'
```

## Deploy to WSO2 Agent Manager

Buildpack config used by Agent Manager:

| Field            | Value                                                  |
| ---------------- | ------------------------------------------------------ |
| Interface        | Chat Agent (`POST /chat`, port `8000`)                 |
| Language         | Python 3.11                                            |
| Start Command    | `python -m uvicorn app:app --host 0.0.0.0 --port 8000` |
| OpenAPI Spec     | `openapi.yaml`                                          |

Environment variables: `OPENAI_API_KEY` (secret), `OPENAI_MODEL` (optional).
