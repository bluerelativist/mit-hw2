# Teacher Engagement Idea Generator - Backend

FastAPI service that calls OpenAI with a strict JSON schema to generate 3–5 structured classroom engagement ideas.

## Setup

1. Create and activate a Python 3.10+ environment.
2. Install dependencies:

```bash
pip install fastapi "uvicorn[standard]" openai pydantic python-dotenv
```

Or with Poetry:

```bash
poetry install
```

3. Set environment variables (python-dotenv is enabled, so a local `.env` file in `backend/` will be auto-loaded):

- `OPENAI_API_KEY` (required)
- `OPENAI_MODEL` (optional, default `gpt-4o-mini`)
- `CORS_ALLOW_ORIGINS` (optional, comma-separated list)

On Windows PowerShell (example):

```powershell
# One-off for current shell
$env:OPENAI_API_KEY = "sk-..."
$env:OPENAI_MODEL = "gpt-4o-mini"
```

Or create a `.env` file in `backend/`:

```
OPENAI_API_KEY=sk-...
OPENAI_MODEL=gpt-4o-mini
```

## Run locally

```bash
uvicorn main:app --host 0.0.0.0 --port 8000 --reload
```

Health check: `GET /health`

Generate ideas: `POST /generate`

Request body example:

```json
{
  "subject": "Mathematics",
  "grade_level": "6th Grade",
  "topic": "Fractions",
  "count": 4
}
```

## Deploy to Render

1. Create a new Web Service.
2. Build Command: `pip install -r requirements.txt` (or use Poetry in Build Command).
3. Start Command: `uvicorn main:app --host 0.0.0.0 --port $PORT`
4. Add Environment Variable: `OPENAI_API_KEY` (required). Optionally add `OPENAI_MODEL`, `CORS_ALLOW_ORIGINS`.

## Security

- Never commit secrets. Use Render/Vercel environment variables. Local `.env` is git-ignored.
- CORS is limited by default; override with `CORS_ALLOW_ORIGINS` if needed.
