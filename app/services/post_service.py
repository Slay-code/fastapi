from fastapi import Depends

from sqlalchemy import select

from core.models import Post, SessionDep
from core.schemas import PostCreate, UserSchema
from .user_service import get_current_active_user


async def add_post(session: SessionDep, post_data: PostCreate, user: UserSchema = Depends(get_current_active_user)):
    post = Post(
        title=post_data.title,
        description=post_data.description,
        user_id=user.id,
    )
    session.add(post)
    await session.commit()
    
    return post
    