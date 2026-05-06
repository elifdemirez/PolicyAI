from fastapi import APIRouter
from pydantic import BaseModel

router = APIRouter(prefix="/api", tags=["PolicyPilot AI"])

class AskRequest(BaseModel):
    question: str
    top_k: int = 5

@router.get("/health")
def health_check():
    return {"status": "ok"}

@router.get("/documents")
def list_documents():
    return {
        "documents": [
            "return_policy.md",
            "kvkk_policy.md",
            "customer_complaint_process.md",
            "insurance_claim_process.md",
            "employee_data_security.md",
            "access_control_policy.md",
            "ai_assistant_usage_policy.md",
            "incident_management_process.md",
            "faq.md",
        ]
    }

@router.post("/ask")
def ask_question(payload: AskRequest):
    # Step 6'da burayı gerçek RAG pipeline'a bağlayacağız.
    return {
        "question": payload.question,
        "answer": "RAG pipeline henüz bağlanmadı. Sonraki adımda doküman okuma, chunking, embedding ve Chroma eklenecek.",
        "sources": [],
        "risk_level": "unknown",
        "requires_human_approval": False,
        "confidence": "low"
    }
