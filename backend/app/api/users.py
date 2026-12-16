from fastapi import APIRouter, Depends, HTTPException, status
from app.schemas.user import UserOut
from fastapi.security import OAuth2PasswordBearer
from typing import Annotated
from app.core.security import decode_token
from sqlalchemy.ext.asyncio import AsyncSession
from app.db.session import get_db
import uuid
from app.models import User

router = APIRouter(prefix="/users", tags=["users"])
oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/auth/login")

@router.get("/my_profile", response_model=UserOut)
async def get_my_profile(token: Annotated[str, Depends(oauth2_scheme)], db: Annotated[AsyncSession, Depends(get_db)]):
    print("Execute user endpoint!")
    user_id = decode_token(token, "access")

    if user_id is None:
        raise HTTPException(
            status_code = status.HTTP_401_UNAUTHORIZED,
            detail="Invalid Credential!",
            headers={"WWW-Authenticate": "Bearer"}
        )

    user = await db.get(User, uuid.UUID(user_id))
    return user