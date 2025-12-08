import os
import base64
import requests
from dotenv import load_dotenv
from pathlib import Path
from google import genai
from google.genai import types
from PIL import Image
from io import BytesIO

from fastapi import FastAPI, Form
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.responses import RedirectResponse


load_dotenv()
GOOGLE_API_KEY = os.environ["GOOGLE_API_KEY"]
client = genai.Client(api_key=GOOGLE_API_KEY)


app = FastAPI()
origins = ["http://127.0.0.1:8000"]

app.add_middleware(
    CORSMiddleware,
    allow_origins = origins,
    allow_methods = ["*"],
    allow_headers = ["*"],
)

frontend_path = Path(__file__).resolve().parent.parent / "frontend"
if not frontend_path.exists():
    raise FileNotFoundError(f"Frontend folder not found at {frontend_path}")


app.mount("/static", StaticFiles(directory=frontend_path), name="static")


@app.get("/")
async def root():
    return RedirectResponse("/generation.html")


def pil_to_inline_data(img: Image.Image, mime="image/png"):
    buf = BytesIO()
    img.save(buf, format="PNG")
    b64 = base64.b64encode(buf.getvalue()).decode()
    return types.Part(
        inline_data=types.Blob(
            mime_type=mime,
            data=b64
        )
    )

def load_image_from_url(url: str) -> Image.Image:
    resp = requests.get(url)
    resp.raise_for_status()
    return Image.open(BytesIO(resp.content))

def load_image(source: str) -> Image.Image:
    if source.startswith("http://") or source.startswith("https://"):
        return load_image_from_url(source)
    else:
        return Image.open(source)

def generate(prompt: str, image_sources: list[str] | None = None):
    contents = [types.Part(text=prompt)]
    if image_sources:
        for src in image_sources:
            img = load_image(src)
            contents.append(pil_to_inline_data(img))

    response = client.models.generate_content(
        model="gemini-2.5-flash-image",
        contents=contents,
        config=types.GenerateContentConfig(
            image_config=types.ImageConfig(
                aspect_ratio="16:9",
            )
        )
    )
    return response


@app.post("/generate")
async def generate_route(
    prompt: str = Form(...),
    img1: str | None = Form(None),
    img2: str | None = Form(None),
    img3: str | None = Form(None),
):
    images = [u for u in [img1, img2, img3] if u]
    resp = generate(prompt, images)

    output_base64 = None
    for part in resp.parts:
        if part.inline_data:
            output_base64 = part.inline_data.data

    return {"image": output_base64}
