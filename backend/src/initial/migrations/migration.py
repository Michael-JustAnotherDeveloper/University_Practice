from pathlib import Path

import ssl
import aiofiles
import aioboto3

from sqlalchemy.ext.asyncio import AsyncEngine, AsyncSession
from sqlalchemy import select

from config.config import TransactionPaths, S3Config
from models.app import Article
from crypto.key_generator import generate_determined_key
from errors.migration_errors import SQLTransactionError, S3TransactionError


async def read_file(path: str | Path) -> str:
    async with aiofiles.open(path, mode="r", encoding="utf-8") as file:
        return await file.read()


def system_ca_bundle() -> str | bool:
    cafile = ssl.get_default_verify_paths().cafile
    if cafile and Path(cafile).exists():
        return cafile
    for candidate in ("/etc/ssl/certs/ca-certificates.crt", "/etc/pki/tls/certs/ca-bundle.crt"):
        if Path(candidate).exists():
            return candidate
    return True


async def upload_blob(
    s3_session: aioboto3.Session,
    s3_cfg: S3Config,
    blob: bytes,
    key: str,
    content_type: str = "text/html",
):
    async with s3_session.client(
        "s3",
        endpoint_url=s3_cfg.endpoint_url,
        verify=system_ca_bundle(),
    ) as s3_client:

        await s3_client.put_object(
            Body=blob,
            Bucket=s3_cfg.bucket_name,
            Key=key,
            ContentType=content_type,
        )


def split_sql_statements(sql_script: str) -> list[str]:
    statements: list[str] = []
    buffer: list[str] = []
    in_quote = False
    i = 0
    while i < len(sql_script):
        ch = sql_script[i]
        buffer.append(ch)
        if ch == "'":
            if in_quote and i + 1 < len(sql_script) and sql_script[i + 1] == "'":
                buffer.append(sql_script[i + 1])
                i += 2
                continue
            in_quote = not in_quote
        elif ch == ";" and not in_quote:
            stmt = "".join(buffer).strip().rstrip(";").strip()
            lines = [line for line in stmt.splitlines() if not line.strip().startswith("--")]
            stmt_clean = "\n".join(lines).strip()
            if stmt_clean:
                statements.append(stmt_clean)
            buffer = []
        i += 1
    tail = "".join(buffer).strip()
    if tail:
        lines = [line for line in tail.splitlines() if not line.strip().startswith("--")]
        tail_clean = "\n".join(lines).strip()
        if tail_clean:
            statements.append(tail_clean)
    return statements


async def run_sql_script(engine: AsyncEngine, sql_script: str):
    async with engine.begin() as conn:
        for statement in split_sql_statements(sql_script):
            await conn.exec_driver_sql(statement)


async def sqlite_initial_migration(engine: AsyncEngine):

    paths = (
        TransactionPaths.roadmaps,
        TransactionPaths.articles,
        TransactionPaths.levels,
    )

    try:
        for path in paths:
            script = await read_file(path)
            await run_sql_script(engine, script)

    except Exception as e:
        raise SQLTransactionError from e


async def blob_initial_migration(
    session: AsyncSession, s3_session: aioboto3.Session, s3_cfg: S3Config
):

    if isinstance(s3_cfg, type):
        s3_cfg = s3_cfg()

    stmt = select(Article.html_path, Article.title, Article.content_type)
    result = await session.execute(stmt)

    articles = result.tuples().all()

    try:
        for local_path, title, content_type in articles:

            html_content = await read_file(local_path)
            html_bytes = html_content.encode("utf-8")

            s3_key = generate_determined_key(title)

            await upload_blob(
                s3_session=s3_session,
                s3_cfg=s3_cfg,
                blob=html_bytes,
                key=s3_key,
                content_type=f"{content_type}; charset=utf-8",
            )

    except Exception as e:
        raise S3TransactionError from e
