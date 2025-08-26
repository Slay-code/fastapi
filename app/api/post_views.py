from fastapi import APIRouter, Depends

from core.models import SessionDep
from core.schemas import PostCreate, UserSchema, PostResponse
from services.user_service import get_current_active_user
from services.post_service import add_post, del_post, list_posts


router = APIRouter(prefix='/posts', tags=['Posts'])


@router.post('/create')
async def create_post(session: SessionDep, post_data: PostCreate, user: UserSchema = Depends(get_current_active_user)):
    post = await add_post(session=session, post_data=post_data, user=user)
    
    return {
        'success': 'Пост успешно создан!',
        'data': post
    }
    
    
@router.get('/', response_model=list[PostResponse])
async def get_posts(session: SessionDep):
    return await list_posts(session=session)
    
    
@router.delete('/delete/{post_id}')
async def delete_post(session: SessionDep, post_id: int, user: UserSchema = Depends(get_current_active_user)):
    await del_post(session=session, post_id=post_id, user=user)
    
    return {
        'success': True,
        'message': 'Post deleted'
    }