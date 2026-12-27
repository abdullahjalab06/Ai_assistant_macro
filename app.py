import os
from typing import Literal

from dotenv import load_dotenv
from fastapi import FastAPI, HTTPException, Request
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from pydantic import BaseModel

from rag.llm import ask_ai
from services.anam_services import create_anam_session

load_dotenv(override=True)
COMPANY_ID = int(os.getenv("COMPANY_ID", "4"))  # أي شركة بتشتغل على هالشاشة

app = FastAPI()
app.mount("/static", StaticFiles(directory="static"), name="static")
templates = Jinja2Templates(directory="templates")


@app.get("/")
def home(request: Request):
    return templates.TemplateResponse(request=request, name="index.html")


@app.get("/anam/session-token")
def get_anam_session_token(portrait: bool = True):
    try:
        return {"sessionToken": create_anam_session(portrait)}
    except Exception as e:
        print(f"Anam session error: {e}")
        raise HTTPException(500, "Failed to create Anam session")


class Message(BaseModel):
    role: Literal["user", "assistant"]
    content: str


class TextQuestion(BaseModel):
    question: str
    history: list[Message] = []


@app.post("/ask-text")
def ask_text(body: TextQuestion):
    history = [m.model_dump() for m in body.history[-8:]]
    return {"answer": ask_ai(body.question, COMPANY_ID, history)}
