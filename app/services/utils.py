import jwt
import bcrypt
from datetime import datetime, timedelta

from core.config import settings


def encode_jwt(
    payload: dict,
    private_key: str = settings.jwt.private_key_path.read_text(),
    algorithm: str = settings.jwt.algorithm,
    expire_min: int = settings.jwt.access_token_expire_minutes,
    expire_timedelta: timedelta | None = None
):
    to_encode = payload.copy()
    now = datetime.utcnow()
    
    if expire_timedelta:
        expire = now + expire_timedelta
    else:
        expire = now + timedelta(minutes=expire_min)
        
    to_encode.update(
        exp=expire,
        iat=now
    )
    encoded = jwt.encode(payload=to_encode, key=private_key, algorithm=algorithm)

    return encoded


def decode_jwt(
    token: str | bytes,
    public_key: str = settings.jwt.public_key_path.read_text(),
    algorithm: str = settings.jwt.algorithm,
):
    decoded = jwt.decode(jwt=token, key=public_key, algorithms=[algorithm])
    
    return decoded


def hash_password(password: str):
    salt = bcrypt.gensalt()
    pwd_bytes = password.encode()
    return bcrypt.hashpw(pwd_bytes, salt).decode()
    

async def validate_password(password: str, hashed_password: str):
    return bcrypt.checkpw(
        password=password.encode(),
        hashed_password=hashed_password.encode()
    )