# PolicyPilot AI Architecture

```text
User
  ↓
Streamlit UI
  ↓
FastAPI Backend
  ↓
LangGraph Agent Workflow
  ↓
Risk Checker + PII Masking
  ↓
Hybrid Retriever
  ├── Vector Search
  └── BM25 Search
  ↓
Reranker
  ↓
LLM Answer Generator
  ↓
Answer + Sources + Risk Level
  ↓
SQLite Logs + Monitoring Dashboard
```
