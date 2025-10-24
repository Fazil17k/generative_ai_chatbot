from fastapi import APIRouter, HTTPException
from models.chat_model import ChatRequest, ChatResponse
from services.langchain_service import generate_response
from database.db import save_chat

router = APIRouter(prefix="/chat", tags=["Chatbot"])

@router.post("/", response_model=ChatResponse)
def chat_endpoint(payload: ChatRequest):
    user_text = payload.message.strip()
    if not user_text:
        raise HTTPException(status_code=400, detail="Empty message")

    try:
        bot_reply = generate_response(user_text)
    except Exception as e:
        bot_reply = f"Error generating response: {e}"

    # Save history
    try:
        save_chat(user_text, bot_reply)
    except Exception:
        pass

    return {"reply": bot_reply}
