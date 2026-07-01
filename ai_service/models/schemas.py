from pydantic import BaseModel
from typing import List, Optional, Dict, Any

class ChatRequest(BaseModel):
    message: str
    session_id: Optional[str] = "default_session"

class ChatResponse(BaseModel):
    response: str
    session_id: str
    source_products: List[Dict[str, Any]] = []

class RecommendationRequest(BaseModel):
    user_id: int
    limit: Optional[int] = 5

class RecommendationResponse(BaseModel):
    user_id: int
    recommended_products: List[Dict[str, Any]]
