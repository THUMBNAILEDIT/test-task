import base64
import requests
from typing import List, Optional

from fastapi import HTTPException
from google import genai
from google.genai import types

from .config import GOOGLE_API_KEY

client = genai.Client(api_key=GOOGLE_API_KEY)


def _download_image(url: str) -> tuple[bytes, str]:
    if not url.startswith(("http://", "https://")):
        raise HTTPException(status_code=400, detail=f"Invalid URL: {url}")
    try:
        r = requests.get(url, timeout=30, headers={"User-Agent": "Mozilla/5.0"})
        r.raise_for_status()
        mime = (r.headers.get("Content-Type") or "image/png").split(";")[0].strip().lower()
        allowed = {"image/png", "image/jpeg", "image/webp"}
        if mime not in allowed:
            # інколи сервер не дає Content-Type або дає щось типу application/octet-stream
            # тоді пробуємо хоч би за URL-розширенням
            lower_url = url.lower()
            if lower_url.endswith((".jpg", ".jpeg")):
                mime = "image/jpeg"
            elif lower_url.endswith(".webp"):
                mime = "image/webp"
            elif lower_url.endswith(".png"):
                mime = "image/png"
            else:
                raise HTTPException(status_code=400, detail=f"Unsupported ref image Content-Type: {mime or 'missing'}")
        return r.content, mime
    except requests.RequestException as e:
        raise HTTPException(status_code=400, detail=f"Failed to download ref image: {str(e)}")

def _inline_part(img_bytes: bytes, mime_type: str) -> types.Part:
    return types.Part(inline_data=types.Blob(mime_type=mime_type, data=img_bytes))


def generate_image(prompt: str, refs: Optional[List[str]] = None) -> bytes:
    parts: List[types.Part] = [types.Part(text=prompt)]


    for url in (refs or []):
        img_bytes, mime = _download_image(url)
        parts.append(_inline_part(img_bytes, mime))


    resp = client.models.generate_content(
    model="gemini-2.5-flash-image",
    contents=parts,
    config=types.GenerateContentConfig(
        response_modalities=["IMAGE"],
        system_instruction="Return only an image. Do not return text.",
        image_config=types.ImageConfig(aspect_ratio="16:9"),
    ),
)

    for part in resp.parts:
        if getattr(part, "inline_data", None):
            data = part.inline_data.data
            return data if isinstance(data, (bytes, bytearray)) else base64.b64decode(data)

    raise RuntimeError("Gemini returned no image")

    