from jwt.exceptions import InvalidTokenError
from datetime import timedelta

from fastapi import Form, HTTPException, status, Depends
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from sqlalchemy import select

from core.schemas import UserCreate, UserSchema
from core.models import User, SessionDep
from core.config import settings
from .utils import hash_password, validate_password, decode_jwt, encode_jwt

http_bearer = HTTPBearer(auto_error=False)

TOKEN_TYPE_FIELD = "type"
ACCESS_TOKEN_TYPE = "access"
REFRESH_TOKEN_TYPE = "refresh"


async def register(data_for_register: UserCreate, session: SessionDep):
    user = User(
        username=data_for_register.username,
        password=hash_password(data_for_register.password),
    )
    session.add(user)
    await session.commit()

    return user


async def get_user(session: SessionDep, username: str):
    query = select(User).where(User.username == username)
    result = await session.execute(query)
    return result.scalar_one_or_none()


async def get_user_by_id(session: SessionDep, id: int):
    query = select(User).where(User.id == id)
    res = await session.execute(query)
    return res.scalar_one_or_none()


async def validate_auth_user(
    session: SessionDep, username: str = Form(), password: str = Form()
):
    unauthed_exp = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid username or password"
    )

    if not (user := await get_user(session=session, username=username)):
        raise unauthed_exp

    if await validate_password(password=password, hashed_password=user.password):
        return user

    raise unauthed_exp


async def create_jwt(
    token_type: str,
    token_data: dict,
    expire_minutes: int = settings.jwt.access_token_expire_minutes,
    expire_timedelta: timedelta | None = None,
):
    payload = {TOKEN_TYPE_FIELD: token_type}
    payload.update(token_data)
    return encode_jwt(
        payload=payload,
        expire_min=expire_minutes,
        expire_timedelta=expire_timedelta
    )
    
    
async def create_access_token(user: UserSchema):
    payload = {
        "sub": str(user.id),
        "username": user.username,
        "is_active": user.is_active,
        "is_superuser": user.is_superuser,
    }

    return await create_jwt(token_type=ACCESS_TOKEN_TYPE, token_data=payload)


async def create_refresh_token(user: UserSchema):
    payload = {"sub": str(user.id)}

    return await create_jwt(
        token_type=REFRESH_TOKEN_TYPE,
        token_data=payload,
        expire_timedelta=timedelta(days=settings.jwt.refresh_token_expire_days)
    )
    
    
async def validate_token_type(payload: dict, token_type: str):
    current_token_type = payload.get(TOKEN_TYPE_FIELD)
    if current_token_type == token_type:
        return True
    
    raise HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail=f"Invalid token error"
    )
    
    
async def get_current_token_payload(
    token: HTTPAuthorizationCredentials = Depends(http_bearer)
):     
    try:
        payload: dict = decode_jwt(token=token.credentials)
    except (InvalidTokenError, Exception):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail=f"Invalid token error"
        )
    
    return payload


async def get_current_auth_user(
    session: SessionDep,
    payload: dict = Depends(get_current_token_payload)
):
    
    await validate_token_type(payload=payload, token_type=ACCESS_TOKEN_TYPE)
    
    id = int(payload.get('sub'))
    if user := await get_user_by_id(session=session, id=id):
        return user
    
    raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail=f"Invalid token error"
        )
    
    
async def get_current_auth_user_for_refresh(
    session: SessionDep,
    payload: dict = Depends(get_current_token_payload)
):
    await validate_token_type(payload=payload, token_type=REFRESH_TOKEN_TYPE)
    
    id = int(payload.get('sub'))
    if user := await get_user_by_id(session=session, id=id):
        return user
    
    raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail=f"Invalid token error"
        )


async def get_current_active_user(
    user: UserSchema = Depends(get_current_auth_user)
):
    if user.is_active:
        return user

    raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="User inactive")


async def get_super_user(user: UserSchema = Depends(get_current_active_user)):
    if user.is_superuser:
        return user
    
    raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail='Insufficient permissions')