from fastapi import FastAPI, Form, Request, BackgroundTasks, HTTPException, Depends
from fastapi.responses import Response, RedirectResponse, JSONResponse
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from pathlib import Path
import traceback

from backend.config import SUPABASE_URL, SUPABASE_ANON_KEY
from backend.generation import generate_image
from backend.auth import get_dev_user

from backend.db import init_db
from db.supabase_db import (
    supabase,
    create_generation,
    upload_png,
    mark_ready as db_mark_ready,
    mark_failed,
    list_generations as db_list_generations,
)


app = FastAPI()

@app.get("/config")
def get_public_config():
    return {
        "supabaseUrl": SUPABASE_URL,
        "supabaseAnonKey": SUPABASE_ANON_KEY,
    }

@app.exception_handler(Exception)
async def all_exception_handler(request: Request, exc: Exception):
    traceback.print_exc()
    return JSONResponse(
        status_code=500,
        content={"detail": str(exc)}
    )


init_db()

OUT_DIR = Path(__file__).resolve().parent / "outputs"
OUT_DIR.mkdir(exist_ok=True)


frontend_path = Path(__file__).resolve().parent.parent / "frontend"
app.mount("/static", StaticFiles(directory=frontend_path), name="static")

app.mount("/static_outputs", StaticFiles(directory=OUT_DIR), name="static_outputs")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.get("/")
def root():
    return RedirectResponse("/static/generation.html")

@app.get("/history")
def history(req: Request, limit: int = 50, clerk_id: str = Depends(get_dev_user)):
    return {"items": db_list_generations(clerk_id, limit)}



@app.get("/health")
def health():
    return {"ok": True}

@app.post("/generate")
def generate(
    prompt: str = Form(...),
    img1: str | None = Form(None),
    img2: str | None = Form(None),
    img3: str | None = Form(None),
):
    refs = [u.strip() for u in [img1, img2, img3] if u and u.strip()]
    if len(refs) > 3:
        raise HTTPException(status_code=400, detail="Max 3 reference images")

    png = generate_image(prompt, refs)
    return Response(content=png, media_type="image/png")
######
def _job(gen_id: str, prompt: str, refs: list[str]):
    try:
        png = generate_image(prompt, refs)
        url = upload_png(gen_id, png)
        db_mark_ready(gen_id, url)
    except Exception as e:
        print("GENERATION FAILED:", e)
        traceback.print_exc()
        mark_failed(gen_id, str(e))

@app.post("/generate_async")
def generate_async(
    req: Request,
    background: BackgroundTasks,
    prompt: str = Form(...),
    img1: str | None = Form(None),
    img2: str | None = Form(None),
    img3: str | None = Form(None),
    clerk_id: str = Depends(get_dev_user),
):
    refs = [u.strip() for u in [img1, img2, img3] if u and u.strip()]
    gen_id = create_generation(prompt, refs)
    background.add_task(_job, gen_id, prompt, refs)
    return {"id": gen_id, "status": "in_progress"}


####
@app.get("/supabase_ping")
def supabase_ping():
    res = supabase.table("generations").select("id").limit(1).execute()
    return {"ok": True, "count": len(res.data)}
