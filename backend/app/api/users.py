from fastapi import APIRouter, Depends
from app.schemas.user import UserOut
from fastapi.security import OAuth2PasswordBearer
from typing import Annotated
from app.core.security import decode_token

router = APIRouter(prefix="/users", tags=["users"])

oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/auth/login")

@router.get("/my_profile", response_model=UserOut)
async def get_my_profile(token: Annotated[str, Depends[oauth2_scheme]]):
    print("Execute user endpoint!")
    user_id = decode_token(token, "access")