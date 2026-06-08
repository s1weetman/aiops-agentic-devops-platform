from fastapi import FastAPI

from app.api.routes import router


app = FastAPI(
    title="AI Ops Multi-Agent DevOps Assistant",
    description="A portfolio-grade multi-agent DevOps incident analysis platform.",
    version="0.1.0"
)

app.include_router(router)
