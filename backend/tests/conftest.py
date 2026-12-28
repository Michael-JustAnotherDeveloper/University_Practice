import os
from datetime import datetime
from pathlib import Path
from types import SimpleNamespace

import pytest
import pytest_asyncio
from sqlalchemy import event
from sqlalchemy.ext.asyncio import create_async_engine, async_sessionmaker

REPO_ROOT = Path(__file__).resolve().parents[2]
os.environ.setdefault("MODEL_PATH", str(REPO_ROOT / "models" / "text_classifier.pkl"))

from models.app import Base, User, Roadmap, Level, Article
from crypto.password import hash_password
from repos.cookie import JWTRepo


@pytest.fixture(scope="session")
def jwt_repo() -> JWTRepo:
    cfg = SimpleNamespace(
        secret_key="unit-test-secret-key-with-sufficient-length",
        algorithm="HS256",
        access_expire_minutes=60,
    )
    return JWTRepo(cfg)


@pytest_asyncio.fixture
async def session_factory(tmp_path):
    db_file = tmp_path / "test.db"
    engine = create_async_engine(f"sqlite+aiosqlite:///{db_file}")

    @event.listens_for(engine.sync_engine, "connect")
    def _enable_fk(dbapi_connection, _):
        dbapi_connection.execute("PRAGMA foreign_keys=ON")

    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)

    factory = async_sessionmaker(engine, expire_on_commit=False)
    yield factory
    await engine.dispose()


@pytest_asyncio.fixture
async def session(session_factory):
    async with session_factory() as s:
        yield s


@pytest_asyncio.fixture
async def seeded_session(session):
    r1 = Roadmap(id=1, name="linux", difficulty="beginners")
    r2 = Roadmap(id=2, name="networks", difficulty="medium")
    session.add_all([r1, r2])
    await session.flush()
    session.add_all(
        [
            Level(id=1, rid=1, level_num=1, title="L1", task="T1", description="D1", cost=10, reward=20),
            Level(id=2, rid=1, level_num=2, title="L2", task="T2", description="D2", cost=20, reward=30),
            Level(id=3, rid=1, level_num=3, title="L3", task="T3", description="D3", cost=30, reward=40),
            Level(id=4, rid=2, level_num=1, title="N1", task="TN1", description="DN1", cost=15, reward=25),
            Level(id=5, rid=2, level_num=2, title="N2", task="TN2", description="DN2", cost=25, reward=35),
        ]
    )
    u1 = User(
        id=1,
        login="alice",
        pass_hash=hash_password("alice-pass"),
        exp_point=50,
        age=25,
        created_at=datetime(2024, 1, 1, 12, 0, 0),
    )
    u2 = User(
        id=2,
        login="bob",
        pass_hash=hash_password("bob-pass"),
        exp_point=10,
        age=None,
        created_at=datetime(2024, 2, 1, 12, 0, 0),
    )
    session.add_all([u1, u2])
    session.add_all(
        [
            Article(id=1, html_path="/tmp/a1.html", content_type="text/html", time_of_reading_minutes=3, title="Alpha", created_at=datetime(2024, 1, 1)),
            Article(id=2, html_path="/tmp/a2.html", content_type="text/html", time_of_reading_minutes=5, title="Beta", created_at=datetime(2024, 2, 1)),
            Article(id=3, html_path="/tmp/a3.html", content_type="text/html", time_of_reading_minutes=7, title="Gamma SQL", created_at=datetime(2024, 3, 1)),
        ]
    )
    await session.commit()
    return session
