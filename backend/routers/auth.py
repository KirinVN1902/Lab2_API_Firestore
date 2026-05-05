from fastapi import APIRouter, Depends
from dependencies import get_current_user

router = APIRouter(prefix="/auth")

@router.post("/login")
async def login(decoded_token: dict = Depends(get_current_user)):
    uid = decoded_token.get('uid')
    return {"status": "success", "message": "Authenticated", "uid": uid}

@router.get("/me")
async def me(decoded_token: dict = Depends(get_current_user)):
    return {
        "uid": decoded_token.get("uid"),
        "email": decoded_token.get("email"),
        "name": decoded_token.get("name"),
        "picture": decoded_token.get("picture")
    }
