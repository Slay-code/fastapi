from datetime import datetime

from pydantic import BaseModel, ConfigDict


class UserCreate(BaseModel):
    username: str
    password: str


class UserSchema(BaseModel):
    model_config = ConfigDict(strict=True)
    
    id: int
    username: str
    is_active: bool
    is_superuser: bool
    
    
class UserResponse(BaseModel):
    id: int
    username: str
    time_register: datetime
    
    
class UserPostResponse(BaseModel):
    id: int
    username: str
    
    
class TokenInfo(BaseModel):
    access_token: str
    refresh_token: str
    token_type: str = 'Bearer'