import os, time, base64, requests
from dotenv import load_dotenv
import mimetypes
import os
from pathlib import Path
from google import genai
from google.genai import types
from PIL import Image
from io import BytesIO

load_dotenv()

GOOGLE_API_KEY = os.environ["GOOGLE_API_KEY"]
client = genai.Client()


#prompt = ("A smiling man travelling across dark souls 3 location")

#image = Image.open(Path(__file__).parent / "reference_image.jpg")
#image2 = Image.open(Path(__file__).parent / "ref2.jpg")

# Converting input data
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

#URL Image Loader
def load_image_from_url(url: str) -> Image.Image:
    resp = requests.get(url)
    resp.raise_for_status()
    return Image.open(BytesIO(resp.content))

#Image loader
def load_image(source: str) -> Image.Image:
    if source.startswith("http://") or source.startswith("https://"):
        return load_image_from_url(source)
    else:
        return Image.open(source)
    
#Output Generation
def generate(prompt: str, image_paths: list[str] | None = None):
    contents = []

    # Adding text
    contents.append(types.Part(text=prompt))

    # Adding image/images
    if image_paths:
        for path in image_paths:
            img = Image.open(path)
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


response = generate("A strong man posing on bodybuilding competition and won the first place", [str(Path(__file__).parent / "reference_image.jpg")])

for part in response.parts:
    if part.text:
        print(part.text)
    elif part.inline_data:
        img = part.as_image()
        out_path = Path(__file__).parent / "generated_image(text+image).png"
        img.save(out_path)
        print("Saved:", out_path)
