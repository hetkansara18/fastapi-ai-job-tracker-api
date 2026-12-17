from typing import Annotated
from app.schemas.user import UserCreate, UserOut
from sqlalchemy.ext.asyncio import AsyncSession
from fastapi import Depends, APIRouter, status, HTTPException
from app.db.session import get_db
from fastapi.concurrency import run_in_threadpool
from app.core.security import hash_password, verify_password, create_access_token, create_refresh_token, decode_token
from app.models.user import User
from sqlalchemy import select
from app.schemas.token import Token, RefreshRequest, AccessToken
from fastapi.security import OAuth2PasswordRequestForm

router = APIRouter(prefix="/auth", tags=["auth"])

@router.post("/signup", response_model=UserOut, status_code=status.HTTP_201_CREATED)
async def signup(user_in: UserCreate, db: Annotated[AsyncSession, Depends(get_db)]):
    email = user_in.email.lower()
    result = await db.execute(select(User).where(User.email==email))
    if result.scalar_one_or_none():
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="Email already exists!")
    hashed = await run_in_threadpool(hash_password, user_in.password)
    user = User(email=email, hashed_password=hashed, full_name=user_in.full_name)

    #staging before commiting to the "Users" table
    db.add(user)

    #saving/commiting to the "Users" table
    await db.commit()

    #refreshing the updated "Users" table
    await db.refresh(user)

    return user

@router.post("/login", response_model=Token)
async def login(
    form_data: Annotated[OAuth2PasswordRequestForm, Depends()],
    db: Annotated[AsyncSession, Depends(get_db)]
):
    email = form_data.username.lower()
    result = await db.execute(select(User).where(User.email==email))
    user = result.scalar_one_or_none()

    login_error = HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Incorrect Email or Password!", headers={"WWW-Authenicate":"Bearer"})

    if user is None:
        raise login_error

    if not await run_in_threadpool(verify_password, form_data.password, user.hashed_password):
        raise login_error

    return Token(
        access_token=create_access_token(str(user.id)), 
        refresh_token=create_refresh_token(str(user.id))
    )

@router.post("/refresh", response_model=AccessToken)
async def refresh(body: RefreshRequest):
    user_id = decode_token(body.refresh_token, "refresh")

    if user_id is None:
        raise HTTPException(
            status_code = status.HTTP_401_UNAUTHORIZED,
            detail = "Invalid refresh token!",
            headers={"WWW-Authenticate":"Bearer"}
        )

    return AccessToken(access_token=create_access_token(user_id))