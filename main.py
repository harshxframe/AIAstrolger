from datetime import datetime
from fastapi import FastAPI, Body
from pydantic import BaseModel
from typing import List, Dict, Any
import asyncio
from ai.aiClient import aiClientFunc

app = FastAPI()


class ChatRequest(BaseModel):
    chatList: List[Dict[str, Any]]
    name: str
    city: str
    country: str
    dob: str
    time: str


@app.get("/health")
async def health():
    return {
        "status": "ok",
        "timestamp": datetime.now(),
    }


@app.post("/chat")
async def chat(request: ChatRequest = Body(...)):
    result = await asyncio.to_thread(
        aiClientFunc,
        request.chatList,
        request.name,
        request.city,
        request.country,
        request.dob,
        request.time
    )

    return {"result": result}
