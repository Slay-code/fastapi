import uvicorn
from contextlib import asynccontextmanager

from fastapi import FastAPI, Depends
from fastapi.responses import ORJSONResponse

from core.models import db_helper
from api.user_views import router as user_router
from api.post_views import router as post_router


@asynccontextmanager
async def lifispan(app: FastAPI):
    yield
    
    await db_helper.dispose()

app = FastAPI(default_response_class=ORJSONResponse)
app.include_router(user_router)
app.include_router(post_router, prefix='/posts', tags=['Posts'])


if __name__ == '__main__':
    uvicorn.run('main:app', reload=True, port=8000)