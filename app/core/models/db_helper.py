from typing import Annotated

from fastapi import Depends
from sqlalchemy.ext.asyncio import create_async_engine, async_sessionmaker, AsyncSession

from core.config import settings


class DataBaseHelper:
    def __init__(self, url: str):
        self.engine = create_async_engine(url=url, echo=True)
        self.session_factory = async_sessionmaker(
            bind=self.engine,
            autoflush=False,
            expire_on_commit=False
        )
        
    async def dispose(self):
        await self.engine.dispose()
        
    async def new_session(self):
        async with self.session_factory() as session:
            yield session
            
            
db_helper = DataBaseHelper(url=str(settings.db.url))

SessionDep = Annotated[AsyncSession, Depends(db_helper.new_session)]