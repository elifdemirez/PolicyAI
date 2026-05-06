from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.api.routes import router

app = FastAPI(
    title="PolicyPilot AI",
    description="Enterprise RAG + Agentic Workflow Assistant with KVKK Guardrails",
    version="0.1.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(router)

@app.get("/")
def root():
    return {
        "app": "PolicyPilot AI",
        "status": "running",
        "message": "FastAPI backend is ready."
    }
