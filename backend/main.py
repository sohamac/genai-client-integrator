import os
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
import time

app = FastAPI(title="GenAI Client Integrator API")

# Allow frontend to connect
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

class QueryRequest(BaseModel):
    query: str
    document_id: str = "default"

class QueryResponse(BaseModel):
    answer: str
    sources: list[str]
    processing_time_ms: int

@app.get("/")
def health_check():
    return {"status": "healthy", "service": "GenAI Integrator Engine"}

@app.post("/api/v1/query", response_model=QueryResponse)
def process_query(request: QueryRequest):
    """
    Process a natural language query against a document knowledge base using RAG.
    (This is a simulated endpoint for the portfolio architecture)
    """
    start_time = time.time()
    
    # In a real scenario, this would route to our LangChain RAG service:
    # return rag_service.query(request.query, request.document_id)
    
    # Simulate LLM processing time
    time.sleep(1.2)
    
    # Simulated intelligent response based on the RAG architecture
    simulated_answer = (
        f"Based on the internal documentation, here is the synthesis for '{request.query}':\n\n"
        "The system utilizes a vector database (ChromaDB) to retrieve semantic matches "
        "before injecting them into the LLM context window. This ensures high-accuracy "
        "responses without hallucinations."
    )
    
    processing_time = int((time.time() - start_time) * 1000)
    
    return QueryResponse(
        answer=simulated_answer,
        sources=["doc_architecture_v2.pdf", "api_specs.md"],
        processing_time_ms=processing_time
    )

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
