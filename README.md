# PolicyPilot AI

**PolicyPilot AI** is an enterprise-oriented RAG and Agentic AI assistant for regulated business processes.

## Current Status

This starter version includes:

- Project folder structure
- Advanced synthetic policy documents
- FastAPI backend starter
- Streamlit frontend starter
- Docker and docker-compose starter
- Evaluation question set

## Run Backend Locally

```bash
cd backend
python -m venv .venv

# Windows
.venv\Scripts\activate

# macOS/Linux
source .venv/bin/activate

pip install -r requirements.txt
uvicorn app.main:app --reload
```

Backend:

```text
http://localhost:8000
```

Swagger:

```text
http://localhost:8000/docs
```

## Run Frontend Locally

In a second terminal:

```bash
cd frontend
python -m venv .venv

# Windows
.venv\Scripts\activate

# macOS/Linux
source .venv/bin/activate

pip install -r requirements.txt
streamlit run streamlit_app.py
```

Frontend:

```text
http://localhost:8501
```

## Next Step

Implement document loading and chunking inside:

```text
backend/app/rag/document_loader.py
backend/app/rag/chunker.py
```
