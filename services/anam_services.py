import os

import httpx
from dotenv import load_dotenv

load_dotenv(override=True)

AVATAR_ID = "780f2cdb-da20-4076-9ca1-e175ace30e05"  # الأفاتار الأخضر الجديد "Abdullah"
VOICE_ID = "8f30629d-4fc0-11f1-84b0-52bacf74fa75"   # صوت Zain اللي اخترته


def create_anam_session(portrait=True):
    width, height = (768, 1152) if portrait else (1152, 768)
    response = httpx.post(
        "https://api.anam.ai/v1/auth/session-token",
        headers={"Authorization": f"Bearer {os.getenv('ANAM_API_KEY')}"},
        json={
            "personaConfig": {
                "name": "Abdullah",
                "avatarId": AVATAR_ID,
                "avatarModel": "cara-4.1-express",
                "voiceId": VOICE_ID,
                "llmId": "CUSTOMER_CLIENT_V1",  # يطفي عقل Anam: الجواب بيجي من بياناتك
                "languageCode": "ar",
            },
            "sessionOptions": {"videoWidth": width, "videoHeight": height, "videoQuality": "high"},
        },
        timeout=15,
    )
    if response.is_error:
        raise RuntimeError(f"Anam {response.status_code}: {response.text}")
    return response.json()["sessionToken"]
