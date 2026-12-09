import os
import requests

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from dotenv import load_dotenv

load_dotenv()

app = FastAPI(
    title="Dify AI Chatflow API",
    description="FastAPI integration with Dify Chatflow",
    version="1.0.0"
)

# CORS configuration
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=False,
    allow_methods=["*"],
    allow_headers=["*"],
)

DIFY_API_KEY = os.getenv("DIFY_API_KEY")
DIFY_API_URL = "https://api.dify.ai/v1/chat-messages"


class ChatRequest(BaseModel):
    query: str
    user: str = "default-user"
    conversation_id: str = ""


@app.get("/")
def home():
    return {
        "status": "success",
        "message": "Dify FastAPI server is running!"
    }


@app.post("/chat")
def chat(request: ChatRequest):

    if not DIFY_API_KEY:
        raise HTTPException(
            status_code=500,
            detail="Dify API key is not configured"
        )

    headers = {
        "Authorization": f"Bearer {DIFY_API_KEY}",
        "Content-Type": "application/json"
    }

    payload = {
        "inputs": {},
        "query": request.query,
        "response_mode": "blocking",
        "user": request.user,
        "conversation_id": request.conversation_id
    }

    try:
        response = requests.post(
            DIFY_API_URL,
            headers=headers,
            json=payload,
            timeout=180
        )

        response.raise_for_status()

        result = response.json()

        return {
            "status": "success",
            "answer": result.get("answer", ""),
            "conversation_id": result.get(
                "conversation_id", ""
            ),
            "message_id": result.get("message_id", "")
        }

    except requests.exceptions.RequestException as e:

        raise HTTPException(
            status_code=502,
            detail=f"Dify API error: {str(e)}"
        )
