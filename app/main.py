from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.database import Base, engine
from app.routes import tickets, analytics, audit_logs


Base.metadata.create_all(bind=engine)


app = FastAPI(
    title="Enterprise Support Workflow Automation API",
    description=(
        "A Python FastAPI backend system for enterprise support ticket management. "
        "Includes CRUD APIs, MySQL database handling, AI-based ticket analysis, "
        "SLA risk detection, audit logs, filtering, and analytics."
    ),
    version="1.0.0"
)


app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


app.include_router(tickets.router)
app.include_router(analytics.router)
app.include_router(audit_logs.router)


@app.get("/health", tags=["Health"])
def health_check():
    return {
        "status": "ok",
        "message": "Enterprise Support Workflow API is running"
    }


@app.get("/", tags=["Root"])
def root():
    return {
        "project": "Enterprise Support Workflow Automation API",
        "docs": "/docs",
        "health": "/health"
    }