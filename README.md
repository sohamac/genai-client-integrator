# GenAI Client Integrator

An enterprise-ready Full-Stack RAG (Retrieval-Augmented Generation) application designed for client integration. 
This project demonstrates the ability to architect secure, containerized AI solutions with modern web frameworks.

## 🏗 Architecture

```mermaid
graph LR
    A[End User] -->|Query| B[React + Vite Frontend]
    B -->|REST API| C[FastAPI Backend]
    C -->|Semantic Search| D[(Vector DB - Chroma)]
    D -->|Context| E[LLM Engine - LangChain]
    E -->|Synthesized Answer| C
    C -->|Response + Sources| B
```

## ✨ Features
*   **Modern Frontend:** Built with React, Vite, and TypeScript. Features a premium "dark glassmorphism" UI aesthetic.
*   **Performant Backend:** Powered by FastAPI, structured to support LangChain pipelines and asynchronous API routing.
*   **Production Ready:** Fully containerized utilizing Docker and `docker-compose` for seamless, isolated deployment in any cloud environment.

## 🚀 Quick Start (Docker)

The easiest way to run the entire stack locally is using Docker.

```bash
# 1. Clone the repository
git clone https://github.com/sohamac/genai-client-integrator.git
cd genai-client-integrator

# 2. Build and spin up the containers
docker-compose up --build
```

The frontend will be available at `http://localhost:80` and the backend API at `http://localhost:8000`.

## 🛠 Tech Stack

| Layer | Technology |
|---|---|
| Frontend | React, Vite, TypeScript, Vanilla CSS |
| Backend | Python, FastAPI, LangChain, Pydantic |
| Infrastructure | Docker, docker-compose |

## 📄 License
MIT License
