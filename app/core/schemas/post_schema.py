from pydantic import BaseModel


class PostCreate(BaseModel):
    title: str
    description: str


class PostSchema(PostCreate):
    id: int
