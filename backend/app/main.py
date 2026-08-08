from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.core.config import settings

# Create the FastAPI application instance.
# title/description show up automatically in the auto-generated docs at /docs
app = FastAPI(
    title=settings.app_name,
    description="A RAG-based chatbot API that answers questions from your documents.",
    version="0.1.0",
)

# CORS = Cross-Origin Resource Sharing.
# Browsers block a React app running on localhost:5173 from calling an API
# on localhost:8000 unless the API explicitly says "this origin is allowed".
# Without this middleware, your future React frontend simply won't be able
# to talk to this backend, you'd see CORS errors in the browser console.
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins_list,
    allow_credentials=True,
    allow_methods=["*"],   # allow GET, POST, etc.
    allow_headers=["*"],
)


@app.get("/health")
def health_check():
    return {
        "status": "ok",
        "app_name": settings.app_name,
        "environment": settings.environment,
    }