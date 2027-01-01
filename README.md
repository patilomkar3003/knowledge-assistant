# AI Document Intelligence & Enterprise Knowledge Assistant
An AI-powered document intelligence system that allows users to upload documents and ask questions using Retrieval-Augmented Generation (RAG).
The application combines **Hybrid Retrieval, Cross-Encoder Reranking, Agentic AI, LangGraph, and Redis** to provide context-aware answers from uploaded documents.

## Key Features
- Upload and manage PDF, DOCX, and TXT documents.
- Extract, process, and chunk document content.
- Generate embeddings using Sentence Transformers.
- Store and retrieve document vectors using Qdrant.
- Hybrid Search combining Dense Retrieval and BM25.
- Reciprocal Rank Fusion (RRF) for combining retrieval results.
- Cross-Encoder Reranking for improving retrieval relevance.
- Agentic workflow using LangGraph and tool calling.
- Redis-backed conversation persistence.
- Interactive Streamlit frontend.
- FastAPI backend with REST APIs.
- PostgreSQL for document metadata storage.


## Architecture
The application follows a containerized, multi-service architecture.
| Component | Technology | Responsibility |
|---|---|---|
| Frontend | Streamlit | User interface and document interaction |
| Backend | FastAPI | API endpoints and application logic |
| Relational Database | PostgreSQL | Document metadata storage |
| Vector Database | Qdrant | Dense vector storage and retrieval |
| Cache & Persistence | Redis | Conversation state and persistence |
| Embeddings | Sentence Transformers | Text embedding generation |
| LLM | Groq | Answer generation |
| Agent Framework | LangGraph | Agentic workflow orchestration |

## Technology Stack
- **Programming Language:** Python
- **Backend:** FastAPI
- **Frontend:** Streamlit
- **RAG:** Hybrid Search, BM25, Dense Retrieval, RRF
- **Reranking:** Cross-Encoder
- **Agentic AI:** LangGraph
- **Databases:** PostgreSQL, Qdrant
- **Caching and State:** Redis
- **Containerization:** Docker, Docker Compose
- **Version Control:** Git and GitHub


## Run Locally Using Docker
### Prerequisites
- Docker Desktop installed and running.
- A Groq API key.

### 1. Clone the Repository
```bash
git clone https://github.com/patilomkar3003/knowledge-assistant.git
cd knowledge-assistant
```

### 2. Configure Environment Variables
Create your own `.env` file using the example:

Windows CMD:
```cmd
copy .env.example .env
```

Open `.env` and configure:
- `GROQ_API_KEY` – Your Groq API key.
- `POSTGRES_PASSWORD` – Choose a secure database password.
- `DATABASE_URL` – Update the password to match `POSTGRES_PASSWORD`.


### 3. Start the Application
```bash
docker compose up -d


Docker Compose automatically pulls the published application images and starts the required services.

### 4. Access the Application

Streamlit Frontend | http://localhost:8501 |
FastAPI Backend | http://localhost:8000 |
API Documentation | http://localhost:8000/docs |

### 5. Stop the Application

```bash
docker compose down
```

**Note:** PostgreSQL, Qdrant, and Redis data are stored in Docker volumes and persist when containers are stopped or removed using `docker compose down`.

To remove containers and all associated named volumes:

```bash
docker compose down -v
```
**Warning:** This permanently deletes the persisted database and vector-store data.


## Project Structure
knowledge-assistant/
│
├── app/
│   ├── routes/
│   │   └── document_routes.py
│   ├── schemas/
│   │   └── document_schema.py
│   ├── services/
│   │   ├── agentic_assistant.py
│   │   ├── document_processor.py
│   │   ├── document_service.py
│   │   ├── embedding_service.py
│   │   ├── hybrid_retrieval.py
│   │   ├── redis_service.py
│   │   ├── reranking_service.py
│   │   ├── sparse_retrieval.py
│   │   ├── text_cleaner.py
│   │   ├── text_splitter.py
│   │   └── vector_db_service.py
│   ├── database.py
│   ├── document_model.py
│   └── main.py
│
├── frontend/
│   └── app.py
│
├── docker/
│   └── postgres/
│       └── init.sql
│
├── uploads/
├── Dockerfile
├── Dockerfile.frontend
├── docker-compose.yml
├── .dockerignore
├── .env.example
├── requirements.txt
└── README.md

## Author

Omkar Patil
AI & Data Science Graduate
- GitHub: [@patilomkar3003](https://github.com/patilomkar3003)
- Project Repository: [Knowledge Assistant](https://github.com/patilomkar3003/knowledge-assistant)

If you find this project useful, consider giving it a ⭐ on GitHub!