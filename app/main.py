from fastapi import FastAPI

from app.api.routes import router


app = FastAPI(
    title="AI Ops Agentic DevOps Platform",
    description="A portfolio-grade multi-agent DevOps incident analysis platform.",
    version="0.1.0"
)

app.include_router(router)
