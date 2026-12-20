from fastapi import FastAPI
from sqlalchemy.ext.asyncio import create_async_engine, AsyncEngine, async_sessionmaker

from models.app import Base
from config.config import SQLLiteConn


async def init_models(engine: AsyncEngine):
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)


async def lifespan(app: FastAPI):
    engine = create_async_engine(SQLLiteConn.uri)
    app.state.session_maker = async_sessionmaker(engine)
    await init_models(engine)

    yield

    await engine.dispose()
