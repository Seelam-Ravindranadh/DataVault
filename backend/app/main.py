from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.config import settings
from app.api import (
    auth,
    dashboard,
    transactions,
    customers,
    fraud,
    ingestion,
    pipeline,
    data_quality,
    reports,
    notifications,
)

app = FastAPI(title=settings.APP_NAME, version="1.0.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:5175",
        "http://localhost:5173",
        "http://localhost:3000",
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(auth.router, prefix="/api")
app.include_router(dashboard.router, prefix="/api")
app.include_router(transactions.router, prefix="/api")
app.include_router(customers.router, prefix="/api")
app.include_router(fraud.router, prefix="/api")
app.include_router(ingestion.router, prefix="/api")
app.include_router(pipeline.router, prefix="/api")
app.include_router(data_quality.router, prefix="/api")
app.include_router(reports.router, prefix="/api")
app.include_router(notifications.router, prefix="/api")


@app.get("/health")
def health_check():
    return {"status": "ok", "service": settings.APP_NAME}
