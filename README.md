# GenAI Client Integrator

A small full-stack document Q&A prototype: a FastAPI backend that does real TF-IDF-based retrieval over local text files, and a React (TypeScript + Vite) frontend that queries it. Dockerized for local development.

## What this actually does

- On startup, the backend loads `.txt` files from `backend/data/`, splits them into paragraph chunks, and builds a TF-IDF matrix (scikit-learn).
- `POST /api/v1/query` vectorizes the incoming question, ranks chunks by cosine similarity, and returns the best-matching passage(s) plus their source filename(s).
- This is genuine retrieval, not a hardcoded response. It runs standalone, no API keys required.

## What this does not do (yet)

- **No LLM call.** The endpoint returns retrieved passages directly rather than an LLM-synthesized answer. Wiring in an OpenAI/Anthropic call to summarize the retrieved context would be the natural next step.
- **No dense embeddings / vector DB.** TF-IDF matches on shared vocabulary, not semantic meaning. A production version would use a real embedding model + a vector store like Chroma or FAISS.
- **No authentication or multi-tenancy.** There's no user/session concept and no per-tenant data isolation. Every request currently sees the same shared document set.

If you're evaluating this as a portfolio piece: treat it as a working retrieval scaffold with an honest, documented gap between "what's implemented" and "what a production RAG system needs."

## Architecture

- **Backend:** FastAPI, scikit-learn (TF-IDF + cosine similarity), Python 3.11+
- **Frontend:** React + TypeScript + Vite
- **Infra:** Docker, docker-compose

## Running locally

### With Docker Compose (recommended)

```bash
docker compose up --build
```

Backend will be available at `http://localhost:8000`, frontend at whatever port is configured in `docker-compose.yml`.

### Backend only, without Docker

```bash
cd backend
python -m venv .venv
source .venv/bin/activate  # Windows: .venv\Scripts\activate
pip install -r requirements.txt
uvicorn main:app --reload
```

Health check: `GET http://localhost:8000/` returns `{"status": "healthy", "documents_loaded": N}`.

Query: 
```bash
curl -X POST http://localhost:8000/api/v1/query \
  -H "Content-Type: application/json" \
  -d '{"query": "how does retrieval work?"}'
```

### Frontend only

```bash
cd frontend
npm install
npm run dev
```

## Configuration

| Env var | Default | Purpose |
|---|---|---|
| `ALLOWED_ORIGINS` | `http://localhost:5173,http://localhost:3000` | Comma-separated list of origins allowed by CORS |

## Known Limitations

- TF-IDF retrieval only; no semantic embeddings.
- No LLM-based answer synthesis.
- No auth, sessions, or multi-tenant isolation.
- Document set is a small static folder, not a real ingestion pipeline.

These are documented intentionally rather than glossed over -- this is a retrieval scaffold, and the gaps above are the concrete next steps to make it production-grade.

## License

MIT
