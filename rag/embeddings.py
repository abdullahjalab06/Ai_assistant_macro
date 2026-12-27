import os

from dotenv import load_dotenv
from google import genai

from db.database import Chunk
from rag.chunker import text_splitter

load_dotenv(override=True)
client = genai.Client(api_key=os.getenv("GOOGLE_API_KEY"))


def create_embedding(text):
    """يحوّل النص لـ 3072 رقم بيمثلوا معناه."""
    response = client.models.embed_content(model="gemini-embedding-001", contents=text)
    return response.embeddings[0].values


def index_file(session, company_id, file_id, text):
    """يقطّع النص ويضيف كل قطعة مع متجهها. الحفظ النهائي على اللي ناداها."""
    parts = text_splitter.split_text(text)
    for part in parts:
        session.add(Chunk(
            company_id=company_id,
            file_id=file_id,
            content=part,
            embedding=create_embedding(part),
        ))
    return len(parts)
