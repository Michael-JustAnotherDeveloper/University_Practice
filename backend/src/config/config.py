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


def _parse_cookie_secure(raw: str | None) -> bool:
    return (raw or "").strip().lower() in {"1", "true", "yes", "on"}


@dataclass(frozen=True)
class CookieConfig:
    secure: bool = _parse_cookie_secure(os.getenv("COOKIE_SECURE"))


@dataclass(frozen=True)
class SQLLiteConn:
    database_name: str = "app.db"
    database_path: Path = Path(__file__).parent.parent.parent / database_name
    uri: str = f"sqlite+aiosqlite:///{database_path}"


def _parse_expire_minutes(raw: str | None) -> int:
    if not raw:
        return 60 * 24
    import ast

    ops = {ast.Add: lambda a, b: a + b, ast.Sub: lambda a, b: a - b, ast.Mult: lambda a, b: a * b, ast.Div: lambda a, b: a / b}

    def eval_node(node):
        if isinstance(node, ast.Expression):
            return eval_node(node.body)
        if isinstance(node, ast.Constant) and isinstance(node.value, (int, float)):
            return node.value
        if isinstance(node, ast.BinOp) and type(node.op) in ops:
            return ops[type(node.op)](eval_node(node.left), eval_node(node.right))
        raise ValueError(f"Unsupported expression in JWT_ACCESS_EXPIRE_MINUTES: {raw!r}")

    return int(eval_node(ast.parse(raw, mode="eval")))


@dataclass(frozen=True)
class JWTConfig:
    secret_key: str = os.getenv("JWT_SECRET_KEY")
    algorithm: str = os.getenv("JWT_ALGORITHM")
    access_expire_minutes: int = _parse_expire_minutes(os.getenv("JWT_ACCESS_EXPIRE_MINUTES"))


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

