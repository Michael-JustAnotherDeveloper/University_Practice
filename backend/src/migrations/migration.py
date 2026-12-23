from sqlalchemy.ext.asyncio import AsyncEngine, AsyncSession
from sqlalchemy import select
from typing import BinaryIO
from pathlib import Path

from config.config import TransactionPaths, S3Config
from models.app import Article
from crypto.key_generator import generate_determined_key
from errors.migration_errors import SQLTransactionError, S3TransactionError

import aiofiles
import aioboto3


async def read_file(path: str | Path) -> str:
     async with aiofiles.open(path) as file:
          return file.read()


async def upload_blob(s3_session: aioboto3.Session, s3_cfg: S3Config, blob: BinaryIO, key: str):
    async with s3_session.client("s3", endpoint_url=s3_cfg.endpoint) as s3_client:
        await s3_client.upload_fileobj(Fileobj=blob, Bucket=s3_cfg.bucket_name, Key=key)


async def run_sql_script(engine: AsyncEngine, sql_script: str):
    async with engine.begin() as conn:
        await conn.run_sync(
            lambda sync_conn: sync_conn.connection.executescript(sql_script)
        )
    await engine.dispose()


async def sqlite_initial_migration(
    engine: AsyncEngine
):
    articles = TransactionPaths.articles
    levels = TransactionPaths.levels
    roadmaps = TransactionPaths.roadmaps
    for p in articles, levels, roadmaps:
        script = await read_file(p)
        try:
            await run_sql_script(engine, script)
        except Exception as e:
            raise SQLTransactionError from e

async def blob_initial_migration(session: AsyncSession, s3_session: aioboto3.Session, s3_cfg: S3Config):
     stmt = select(Article.html_path, Article.title)
     res = await session.execute(stmt)
     res_list = res.tuples().all()
     for local_path, title in res_list:
        html_content = await read_file(local_path)
        html_bytes = html_content.encode("utf-8")
        s3_key = generate_determined_key(title)
        try:
            await upload_blob(s3_session=s3_session, s3_cfg=s3_cfg, blob=html_bytes, key=s3_key)
        except Exception as e:
            raise S3TransactionError from e
