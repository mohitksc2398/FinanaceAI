from fastapi import FastAPI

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