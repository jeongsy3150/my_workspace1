import os
from functools import lru_cache
from threading import Lock

from dotenv import load_dotenv
from fastapi import FastAPI, HTTPException
from langchain_core.messages import BaseMessage, HumanMessage, SystemMessage
from langchain_openai import ChatOpenAI
from pydantic import BaseModel, Field


load_dotenv(override=True)
app = FastAPI()

system_message = SystemMessage(
    content="당신은 친절한 한국어 도우미입니다. 짧고 간결하게 대답해주세요."
)
histories: dict[str, list[BaseMessage]] = {}
history_lock = Lock()


class ChatRequest(BaseModel):
    thread_id: str = Field(default="default", min_length=1)
    messages: str = Field(min_length=1)


class ChatResponse(BaseModel):
    result: str


@lru_cache(maxsize=1)
def get_model() -> ChatOpenAI:
    model_name = os.getenv("OPENAI_DEFAULT_MODEL") or os.getenv("OPENAI_DEFAUL_MODEL")
    if not model_name or not os.getenv("OPENAI_API_KEY"):
        raise HTTPException(
            status_code=500,
            detail=".env에 OPENAI_API_KEY와 OPENAI_DEFAULT_MODEL을 설정하세요.",
        )
    return ChatOpenAI(model=model_name)


@app.get("/")
def root() -> dict:
    return {"message": "친절한 챗봇입니다."}


@app.post("/chat", response_model=ChatResponse)
def chat(req: ChatRequest) -> ChatResponse:
    user_message = HumanMessage(content=req.messages)
    with history_lock:
        previous = histories.get(req.thread_id, []).copy()

    reply = get_model().invoke([system_message, *previous, user_message])

    with history_lock:
        histories[req.thread_id] = [*previous, user_message, reply][-20:]
    return ChatResponse(result=str(reply.text))

@app.get("/history/{thread_id}")
def get_history(thread_id: str) -> list[dict[str, str]]:
    with history_lock:
        messages = histories.get(thread_id, []).copy()
    history: list[dict[str, str]] = []
    for m in messages:
        if m.type == "human":
            history.append({"role": "user", "content": str(m.text)})
        elif m.type == "ai" and m.text:
            history.append({"role": "assistant", "content": str(m.text)})
    return history


@app.delete("/history/{thread_id}")
def delete_history(thread_id: str) -> dict:
    with history_lock:
        histories.pop(thread_id, None)
    return {"message": f"{thread_id} 대화를 초기화했습니다."}
