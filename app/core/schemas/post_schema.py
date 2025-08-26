# from typing import TYPE_CHECKING
from datetime import datetime

from pydantic import BaseModel

from .user_schema import UserPostResponse

# if TYPE_CHECKING:
#     from . import UserSchema


class PostCreate(BaseModel):
    title: str
    description: str


class PostResponse(BaseModel):
    id: int
    title: str
    description: str
    time_created: datetime
    time_updated: datetime
    user: UserPostResponse
