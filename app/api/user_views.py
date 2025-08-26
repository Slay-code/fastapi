from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import select

from core.models import SessionDep, User
from core.schemas import UserCreate, UserSchema, TokenInfo, UserResponse
from services.user_service import (
    http_bearer,
    register,
    validate_auth_user,
    get_current_active_user,
    get_super_user,
    create_access_token,
    create_refresh_token,
    get_current_auth_user_for_refresh,
)

router = APIRouter(prefix='/users', tags=['Users'], dependencies=[Depends(http_bearer)])


@router.post("/registration", response_model=UserResponse)
async def registration(create_user: UserCreate, session: SessionDep):
    user = await register(create_user, session)
    return user


@router.post("/login", response_model=TokenInfo)
async def login(user: UserSchema = Depends(validate_auth_user)):
    access_token = await create_access_token(user=user)
    refresh_token = await create_refresh_token(user=user)

    return TokenInfo(
        access_token=access_token,
        refresh_token=refresh_token,
    )
    
    
@router.post("/refresh", response_model=TokenInfo)
async def refresh(user: UserSchema = Depends(get_current_auth_user_for_refresh)):
    access_token = await create_access_token(user=user)
    refresh_token = await create_refresh_token(user=user)

    return TokenInfo(
        access_token=access_token,
        refresh_token=refresh_token,
    )


@router.get("/me")
async def profile(user: UserSchema = Depends(get_current_active_user)):
    return {
        "id": user.id,
        "status": user.is_superuser,
        "username": user.username,
    }


@router.get("/all", response_model=list[UserResponse])
async def get_all_users(
    session: SessionDep, user: UserSchema = Depends(get_super_user)
):
    query = select(User).order_by(User.id)
    res = await session.execute(query)
    return res.scalars().all()


@router.delete('/{user_id}')
async def delete_user(session: SessionDep, user_id: int, super_user: UserSchema = Depends(get_super_user)):
    user = await session.get(User, user_id)
    if not super_user.is_superuser:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail='No permission to delete this post'
        )
    await session.delete(user)
    await session.commit()
    
    return {
        'success': True,
        'message': 'User deleted'
    }