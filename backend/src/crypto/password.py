import bcrypt
from hashlib import sha256


def hash_password(pwd: str, rounds: int = 4):
    pwd = bcrypt.hashpw(pwd.encode(), bcrypt.gensalt(rounds))
    return pwd.decode("utf-8")


def match_password(pwd: str, hash: str) -> bool:
    return bcrypt.checkpw(pwd.encode("utf-8"), hash.encode("utf-8"))

