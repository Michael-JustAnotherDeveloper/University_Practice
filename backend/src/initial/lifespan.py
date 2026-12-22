from fastapi import FastAPI
from sqlalchemy.ext.asyncio import create_async_engine, AsyncEngine, async_sessionmaker
import aioboto3

from models.app import Base
from config.config import SQLLiteConn, S3Config
from repos.cookie import JWTRepo
from config.config import JWTConfig


async def init_models(engine: AsyncEngine):
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)


async def lifespan(app: FastAPI):
    engine = create_async_engine(SQLLiteConn.uri)
    s3_cfg = S3Config
    app.state.session_maker = async_sessionmaker(engine)
    app.state.s3_session = aioboto3.Session(
        aws_access_key_id=s3_cfg.access_key_id,
        aws_secret_access_key=s3_cfg.secret_access_key,
        region_name=s3_cfg.region,
    )
    app.state.jwt_repo = JWTRepo(JWTConfig)
    await init_models(engine)

    yield

    await engine.dispose()
