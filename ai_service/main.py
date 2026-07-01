from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
import uvicorn
import os

from routers import search, chatbot, recommend

app = FastAPI(
    title="Luxury E-Commerce AI Microservice",
    description="FastAPI service for RAG Chatbot, Voice & Image Search, and Recommendation engine.",
    version="1.0.0"
)

# CORS configuration
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include routers
app.include_router(search.router, prefix="/api/search", tags=["AI Search"])
app.include_router(chatbot.router, prefix="/api/chatbot", tags=["RAG Chatbot"])
app.include_router(recommend.router, prefix="/api/recommendations", tags=["Recommendation Engine"])

@app.get("/")
def read_root():
    return {
        "status": "online",
        "service": "AI Microservice",
        "endpoints": ["/api/search", "/api/chatbot", "/api/recommendations"]
    }

if __name__ == "__main__":
    port = int(os.getenv("FASTAPI_PORT", 8000))
    uvicorn.run("main:app", host="127.0.0.1", port=port, reload=True)
