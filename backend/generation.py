import os, time, base64, requests
from dotenv import load_dotenv
from pathlib import Path
from io import BytesIO
from PIL import Image

load_dotenv()

buf = BytesIO()
Image.open(Path(__file__).parent / "reference_image.jpg").save(buf, format="PNG")
img_b64 = base64.b64encode(buf.getvalue()).decode()

r = requests.post(
    "https://api.bfl.ai/v1/flux-kontext-max",
    headers={
        "accept": "application/json",
        "x-key": os.environ["BFL_API_KEY"],
        "Content-Type": "application/json",
    },
    json={
        "prompt": "A smiling man drinking cream-soda on the beach",
        "input_image": img_b64,
        "aspect_ratio": "16:9",
    },
).json()

while True:
    time.sleep(0.5)
    result = requests.get(
        r["polling_url"],
        headers={"accept": "application/json", "x-key": os.environ["BFL_API_KEY"]},
        params={"id": r["id"]},
    ).json()
    if result["status"] == "Ready":
        url = result["result"]["sample"]
        out = Path(__file__).parent / "generated_image.png"
        out.write_bytes(requests.get(url).content)
        print("Saved:", out)
        break
    elif result["status"] in ["Error", "Failed"]:
        print("Generation failed.")
        break
