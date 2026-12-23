from fastapi import FastAPI

from backend.app.api.documents import router as documents_router

app = FastAPI(
    title="FINANCEAI",
    description="Enterprise Financial AI, Security & Evaluation Platform",
    version="0.1.0",
)


@app.get("/health")
def health_check():
    return {
        "status": "healthy",
        "service": "FINANCEAI",
    }


# Register document upload routes
app.include_router(
    documents_router,
    prefix="/documents",
    tags=["Documents"],
)