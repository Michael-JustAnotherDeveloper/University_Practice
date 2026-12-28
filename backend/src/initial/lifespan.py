import logging
from fastapi import FastAPI
from sqlalchemy.ext.asyncio import create_async_engine, AsyncEngine, async_sessionmaker
import aioboto3

from models.app import Base
from config.config import SQLLiteConn, S3Config
from repos.cookie import JWTRepo
from config.config import JWTConfig
from initial.migrations.migration import (
    sqlite_initial_migration,
    blob_initial_migration,
)
from errors.migration_errors import S3TransactionError

logger = logging.getLogger(__name__)


async def init_models(engine: AsyncEngine):
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)


async def lifespan(app: FastAPI):
    engine = create_async_engine(SQLLiteConn.uri)
    s3_cfg = S3Config()
    app.state.session_maker = async_sessionmaker(engine, expire_on_commit=False)
    app.state.s3_session = aioboto3.Session(
        aws_access_key_id=s3_cfg.access_key_id,
        aws_secret_access_key=s3_cfg.secret_access_key,
        region_name=s3_cfg.region,
    )
    app.state.jwt_repo = JWTRepo(JWTConfig)
    await init_models(engine)

    # ============ load content ===============
    await sqlite_initial_migration(engine)
    """async with app.state.session_maker() as session:
        try:
            await blob_initial_migration(
                session=session, s3_session=app.state.s3_session, s3_cfg=s3_cfg
            )
        except S3TransactionError as e:
            raise e"""
    # =========================================

    yield

    await engine.dispose()
