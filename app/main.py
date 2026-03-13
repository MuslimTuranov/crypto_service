from contextlib import asynccontextmanager
from fastapi import FastAPI
from app.api.endpoints import router
from app.core.database import init_db, should_skip_db_init

@asynccontextmanager
async def lifespan(_: FastAPI):
    if not should_skip_db_init():
        init_db()
    yield

app = FastAPI(title="Crypto Deribit API", lifespan=lifespan)
app.include_router(router)
