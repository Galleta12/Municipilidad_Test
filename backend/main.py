from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from dotenv import load_dotenv
import uvicorn

# Load environment variables
load_dotenv()

# Import your router
from app.routers.chat import router as chat_router

# Create FastAPI app
app = FastAPI(title="Lima Trámites Chatbot")

# Allow your frontend (e.g., Vue on port 8080)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:8080"],  # ✅ adjust if frontend is elsewhere
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Register chat router
app.include_router(chat_router, prefix="/api/v1/chat")

# Run using Uvicorn programmatically
if __name__ == "__main__":
    uvicorn.run("main:app", host="0.0.0.0", port=8000, reload=True)
