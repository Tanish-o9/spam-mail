from fastapi import APIRouter, HTTPException
import google.generativeai as genai
from typing import List, Dict, Any

from models.schemas import ChatRequest, ChatResponse
from config import get_postgres_connection, GEMINI_API_KEY
from .search import fetch_all_products

router = APIRouter()

# Configure Google Gemini if key is provided
if GEMINI_API_KEY:
    try:
        genai.configure(api_key=GEMINI_API_KEY)
    except Exception as e:
        print(f"[Gemini Config Error] Failed to initialize Gemini API: {e}")

# In-memory session history store
_session_histories = {}

def get_session_history(session_id: str) -> List[Dict[str, str]]:
    if session_id not in _session_histories:
        _session_histories[session_id] = []
    return _session_histories[session_id]

@router.post("/", response_model=ChatResponse)
def product_chatbot(request: ChatRequest):
    user_msg = request.message.lower().strip()
    session_id = request.session_id
    
    # Retrieve product catalog
    all_products = fetch_all_products()
    
    # Simple RAG: find matching products from catalog
    matched_products = []
    for p in all_products:
        name = p["name"].lower()
        desc = p["description"].lower()
        
        # Calculate overlap score
        score = 0
        for word in user_msg.split():
            if len(word) > 2:
                if word in name:
                    score += 3
                if word in desc:
                    score += 1
        
        if score > 1:
            matched_products.append(p)
            
    # Keep top 3 products for LLM context injection
    matched_products = matched_products[:3]
    
    # Retrieve dialog history
    history = get_session_history(session_id)
    history.append({"role": "user", "content": request.message})
    
    # If Gemini API key is configured, use it
    if GEMINI_API_KEY:
        try:
            # Construct RAG Prompt
            context = "Here are the matching products currently available in our luxury store:\n"
            for p in matched_products:
                context += f"- ID: {p['id']}, Name: {p['name']}, Price: INR {p['price']}, Description: {p['description']}\n"
                
            system_instruction = (
                "You are Antigravity, a luxury-focused shopping assistant for an online creative boutique. "
                "The boutique features a dark, gold, and purple aesthetic and sells high-end luxury products. "
                "Answer the user's questions politely, guide their selections, and highlight the matched items below if relevant. "
                "Keep responses concise and extremely premium in tone.\n\n"
                f"{context}\n"
                "Please formulate your response now based on this context and the user history."
            )
            
            # Simple prompt injection matching chat model input
            model = genai.GenerativeModel('gemini-pro')
            chat_context = "\n".join([f"{h['role']}: {h['content']}" for h in history[-5:]])
            full_prompt = f"{system_instruction}\n\nChat History:\n{chat_context}\nassistant:"
            
            response = model.generate_content(full_prompt)
            reply_text = response.text
            
            history.append({"role": "assistant", "content": reply_text})
            return ChatResponse(
                response=reply_text,
                session_id=session_id,
                source_products=matched_products
            )
        except Exception as e:
            print(f"[Gemini API Execution Error] {e}. Falling back to offline AI Agent response.")

    # Offline Fallback RAG Response Generation
    reply_text = ""
    if matched_products:
        reply_text = "I found some exceptional options that perfectly match your creative request:\n\n"
        for p in matched_products:
            reply_text += f"✨ **{p['name']}** — *INR {p['price']}*\n{p['description'][:120]}...\n\n"
        reply_text += "Would you like me to add any of these to your shopping cart or explore detailed reviews?"
    else:
        # Generic premium greetings/dialogues
        if "hello" in user_msg or "hi" in user_msg:
            reply_text = "Welcome to our luxury design atelier. I am your AI concierge. How may I elevate your shopping experience today?"
        elif "cart" in user_msg or "checkout" in user_msg:
            reply_text = "You can access your current selections by clicking the Cart icon. Let me know if you would like me to review your items."
        elif "shipping" in user_msg or "delivery" in user_msg:
            reply_text = "We offer complimentary express shipping across all major locations. Luxury orders are packed in signature black and gold casing."
        else:
            reply_text = (
                "I am here to guide your luxury acquisition journey. "
                "Tell me what kind of products, aesthetics, or materials you are looking for today, and I'll find the perfect match."
            )
            
    history.append({"role": "assistant", "content": reply_text})
    return ChatResponse(
        response=reply_text,
        session_id=session_id,
        source_products=matched_products
    )
