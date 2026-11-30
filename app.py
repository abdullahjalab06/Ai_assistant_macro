import tempfile
import os
from fastapi import FastAPI, UploadFile, File
from llm import ask_ai
from stt import transcribe_file
from services.anam_services import create_anam_session
from fastapi import HTTPException
from fastapi.templating import Jinja2Templates
from fastapi import Request
from fastapi.staticfiles import StaticFiles

app = FastAPI()
app.mount("/static", StaticFiles(directory="static"), name="static")
templates = Jinja2Templates(directory="templates")


@app.get("/")
def home(request: Request):
    return templates.TemplateResponse(
    request=request,
    name="index.html",
    context={}
)

@app.get("/anam/session-token")
def get_anam_session_token():
    try:
        session_token = create_anam_session()

        return {
            "sessionToken": session_token
        }

    except Exception as e:
        print(f"Anam session error: {e}")
        raise HTTPException(
            status_code=500,
            detail="Failed to create Anam session"
        )



@app.post("/ask")
def ask_question(audio: UploadFile = File(...)):

    with tempfile.NamedTemporaryFile(suffix=".wav", delete=False) as temp_audio:
        temp_audio.write(audio.file.read())
        temp_audio_path = temp_audio.name

    try:
        question = transcribe_file(temp_audio_path)
        answer = ask_ai(question, 4)

        return {
            "question": question,
            "answer": answer
        }

    finally:
        os.remove(temp_audio_path)