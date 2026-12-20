from datetime import datetime, timedelta, timezone
from typing import Any
from config.config import JWTConfig
import jwt


def create_update_token(config: JWTConfig, data: dict[str, Any]) -> str:
    to_encode = data.copy()
    expire = datetime.now(timezone.utc) + timedelta(minutes=config.access_expire_minutes)
    to_encode["exp"] = int(expire.timestamp())
    encoded_jwt = jwt.encode(to_encode, config.secret_key, algorithm=config.algorithm)
    return encoded_jwt
