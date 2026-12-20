from dataclasses import dataclass
from dotenv import load_dotenv
from pathlib import Path
import os

load_dotenv()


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

