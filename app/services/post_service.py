from fastapi import Depends, HTTPException, status

from sqlalchemy import select
from sqlalchemy.orm import joinedload

from core.models import Post, SessionDep
from core.schemas import PostCreate, UserSchema
from .user_service import get_current_active_user


async def add_post(session: SessionDep, post_data: PostCreate, user: UserSchema):
    post = Post(
        title=post_data.title,
        description=post_data.description,
        user_id=user.id,
    )
    session.add(post)
    await session.commit()
    
    return post


async def list_posts(session: SessionDep):
    stmt = select(Post).options(joinedload(Post.user))
    posts = await session.execute(stmt)
    return posts.scalars()
    
    
async def del_post(session: SessionDep, post_id: int, user: UserSchema):
    post = await session.get(Post, post_id)
    if not post: 
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail='Post not found'
        )
        
    if post.user_id != user.id and not user.is_superuser:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail='No permission to delete this post'
        )
    await session.delete(post)
    await session.commit()
