from datetime import datetime, timedelta, timezone
from typing import Any

from errors.custom_errors import InvalidJWT
from config.config import JWTConfig
import jwt


class JWTRepo:
    def __init__(self, cfg: JWTConfig):
        self.cfg = cfg

    def create_update_token(self, data: dict[str, Any]) -> str:
        if "id" not in data:
            raise InvalidJWT(f"id not found")
        
        to_encode = data.copy()
        expire = datetime.now(timezone.utc) + timedelta(minutes=self.cfg.access_expire_minutes)
        to_encode["exp"] = int(expire.timestamp())
        to_encode["version"] = "1.0"
        encoded_jwt = jwt.encode(to_encode, self.cfg.secret_key, algorithm=self.cfg.algorithm)
        return encoded_jwt

    def decode_jwt(self, encoded_jwt: str) -> dict[str, Any]:
        data = jwt.decode(encoded_jwt, self.cfg.secret_key, self.cfg.algorithm)
        expected = ["id", "exp", "version"]
        missing = [param for param in expected if data.get(param) is None]
        if missing:
            raise InvalidJWT(f"missing params: {missing}")
        return data

    def check_relevance(self, encoded_jwt: str) -> bool:
        """True if user authorized recently"""
        data = self.decode_jwt(encoded_jwt)
        expires_at = datetime.fromtimestamp(data["exp"], timezone.utc)
        return datetime.now(timezone.utc) < expires_at

    