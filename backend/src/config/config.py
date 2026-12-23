from dataclasses import dataclass
from dotenv import load_dotenv
from pathlib import Path
import os

load_dotenv()

MODEL_PATH = os.getenv("MODEL_PATH")

@dataclass(frozen=True)
class BackendListen:
    port: int = int(os.getenv("BACKEND_PORT"))
    host: str = os.getenv("BACKEND_HOST")


@dataclass(frozen=True)
class SQLLiteConn:
    database_name: str = "app.db"
    database_path: Path = Path(__file__).parent.parent.parent / database_name
    uri: str = f"sqlite+aiosqlite:///{database_path}"


@dataclass(frozen=True)
class JWTConfig:
    secret_key: str = os.getenv("JWT_SECRET_KEY")
    algorithm: str = os.getenv("JWT_ALGORITHM")
    access_expire_minutes: int = int(os.getenv("JWT_ACCESS_EXPIRE_MINUTES"))


@dataclass(frozen=True)
class S3Config:
    endpoint: str = os.getenv("S3_ENDPOINT")
    bucket_name: str = os.getenv("S3_BUCKET_NAME")
    region: str = os.getenv("S3_REGION")
    access_key_id: str = os.getenv("S3_ACCESS_KEY_ID")
    secret_access_key: str = os.getenv("S3_SECRET_ACCESS_KEY")

    @property
    def endpoint_url(self) -> str:
        if self.endpoint.startswith(("http://", "https://")):
            return self.endpoint
        return f"https://{self.endpoint}"


@dataclass(frozen=True)
class TransactionPaths:
    root: Path = Path(__file__).parent.parent / "initial" / "migrations"
    articles: Path = root / "articles.sql"
    levels: Path = root / "levels.sql"
    roadmaps: Path = root / "roadmaps.sql"

