from supabase import create_client, Client
from backend.config import SUPABASE_URL, SUPABASE_TEST_KEY, SUPABASE_BUCKET
from typing import Any
import uuid
from typing import List, Optional


supabase: Client = create_client(SUPABASE_URL, SUPABASE_TEST_KEY)


def create_generation(prompt: str, refs: list[str]) -> str:
    payload = {"prompt": prompt, "refs": refs, "status": "in_progress"}
    res = supabase.table("generations").insert(payload).execute()
    return res.data[0]["id"]



def mark_ready(gen_id: str, image_url: str):
    supabase.table("generations").update({
        "status": "ready",
        "image_url": image_url,
    }).eq("id", gen_id).execute()


def mark_failed(gen_id: str, error: str):
    supabase.table("generations").update({
        "status": "failed",
        "error": error[:1000],
    }).eq("id", gen_id).execute()


def upload_png(gen_id: str, png: bytes) -> str:
    path = f"{gen_id}.png"
    supabase.storage.from_(SUPABASE_BUCKET).upload(
        path,
        png,
        file_options={"content-type": "image/png", "upsert": "true"},
    )
    return supabase.storage.from_(SUPABASE_BUCKET).get_public_url(path)


def list_generations(clerk_id: str, limit: int = 50):
    res = (
        supabase.table("generations")
        .select("id,prompt,refs,status,image_url,created_at,error,clerk_id")
        .eq("clerk_id", clerk_id)
        .order("created_at", desc=True)
        .limit(limit)
        .execute()
    )
    return res.data or []