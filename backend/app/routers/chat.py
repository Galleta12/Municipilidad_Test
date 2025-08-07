from fastapi import APIRouter, HTTPException
from app.models.chat import ChatRequest, ChatResponse
from app.services.llm_service import LLMService

router = APIRouter()
llm = LLMService()

@router.post("/", response_model=ChatResponse)
def post_chat(req: ChatRequest):
    try:
        topic, answer = llm.run(req.message)
        return ChatResponse(topic=topic, response=answer)
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))