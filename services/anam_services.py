
import os
import httpx
from dotenv import load_dotenv

load_dotenv()


def create_anam_session():

    api_key = os.getenv("ANAM_API_KEY")
    persona_id = os.getenv("ANAM_PERSONA_ID")

    if not api_key or not persona_id:
        raise ValueError("Anam configuration is missing")

    url = "https://api.anam.ai/v1/auth/session-token"

    headers = {
        "Authorization": f"Bearer {api_key}",
        "Content-Type": "application/json"
    }

    payload = {
        "personaConfig": {
            "personaId": persona_id
        }
    }

    response = httpx.post(
        url,
        headers=headers,
        json=payload,
        timeout=30
    )

    response.raise_for_status()

    data = response.json()

    return data["sessionToken"]
