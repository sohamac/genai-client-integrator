import os
import time
from pathlib import Path

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

app = FastAPI(title="GenAI Client Integrator API")

# CORS: restrict to explicit origins via env var (comma-separated).
# Wildcard "*" combined with allow_credentials=True is both insecure and
# rejected by browsers, so we default to localhost dev origins instead.
ALLOWED_ORIGINS = os.getenv("ALLOWED_ORIGINS", "http://localhost:5173,http://localhost:3000").split(",")

app.add_middleware(
    CORSMiddleware,
    allow_origins=ALLOWED_ORIGINS,
    allow_credentials=True,
    allow_methods=["GET", "POST"],
    allow_headers=["*"],
)

DATA_DIR = Path(__file__).parent / "data"


class QueryRequest(BaseModel):
    query: str
    document_id: str = "default"


class QueryResponse(BaseModel):
    answer: str
    sources: list[str]
    processing_time_ms: int


class DocumentStore:
    """
    Minimal real retrieval layer: loads text documents from disk and answers
    queries using TF-IDF + cosine similarity. This is intentionally simple
    (no external vector DB or LLM call) so the project runs standalone
    without any API keys, while still doing genuine retrieval rather than
    returning a canned string.

    Swapping in a real vector DB (Chroma/FAISS) and an LLM call for answer
    synthesis is the natural next step -- see README "Known Limitations".
    """

    def __init__(self, data_dir: Path):
        self.chunks: list[str] = []
        self.sources: list[str] = []
        self._load(data_dir)
        self.vectorizer = TfidfVectorizer(stop_words="english")
        if self.chunks:
            self.matrix = self.vectorizer.fit_transform(self.chunks)
        else:
            self.matrix = None

    def _load(self, data_dir: Path):
        if not data_dir.exists():
            return
        for path in sorted(data_dir.glob("*.txt")):
            text = path.read_text(encoding="utf-8")
            # naive paragraph-level chunking
            for para in [p.strip() for p in text.split("\n\n") if p.strip()]:
                self.chunks.append(para)
                self.sources.append(path.name)

    def query(self, question: str, top_k: int = 2):
        if not self.chunks or self.matrix is None:
            return None, []
        query_vec = self.vectorizer.transform([question])
        scores = cosine_similarity(query_vec, self.matrix)[0]
        ranked = sorted(range(len(scores)), key=lambda i: scores[i], reverse=True)
        top = [i for i in ranked[:top_k] if scores[i] > 0]
        if not top:
            return None, []
        matched_sources = list(dict.fromkeys(self.sources[i] for i in top))
        combined = "\n\n".join(self.chunks[i] for i in top)
        return combined, matched_sources


store = DocumentStore(DATA_DIR)


@app.get("/")
def health_check():
    return {"status": "healthy", "service": "GenAI Integrator Engine", "documents_loaded": len(store.chunks)}


@app.post("/api/v1/query", response_model=QueryResponse)
def process_query(request: QueryRequest):
    """
    Retrieve the most relevant document chunk(s) for a query using TF-IDF
    similarity and return them. This performs real retrieval over the files
    in backend/data/. It does not call an LLM to synthesize a natural-language
    answer -- it returns the retrieved passage(s) directly.
    """
    start_time = time.time()

    matched_text, matched_sources = store.query(request.query)

    if matched_text is None:
        answer = "No relevant passage was found in the loaded documents for this query."
        matched_sources = []
    else:
        answer = matched_text

    processing_time = int((time.time() - start_time) * 1000)

    return QueryResponse(
        answer=answer,
        sources=matched_sources,
        processing_time_ms=processing_time,
    )


if __name__ == "__main__":
    import uvicorn

    uvicorn.run(app, host="0.0.0.0", port=8000)
