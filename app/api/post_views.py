from fastapi import APIRouter, Depends

from core.models import SessionDep
from core.schemas import PostCreate, UserSchema
from services.user_service import get_current_active_user
from services.post_service import add_post


router = APIRouter()


@router.post('/create')
async def create_post(session: SessionDep, post_data: PostCreate, user: UserSchema = Depends(get_current_active_user)):
    post = await add_post(session=session, post_data=post_data, user=user)
    
    return {
        'success': 'Пост успешно создан!',
        'data': post
    }