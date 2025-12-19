from fastapi import Request, HTTPException

def get_dev_user(req: Request) -> str:
    user = req.headers.get("X-Dev-User")
    if not user:
        raise HTTPException(status_code=401, detail="Missing X-Dev-User")
    return user