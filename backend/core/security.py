import logging
from datetime import datetime, timedelta
from typing import Any, Union
from jose import jwt, JWTError
import bcrypt

logger = logging.getLogger("mountainai.security")

# Kunci rahasia untuk JWT (Di produksi, ini WAJIB dari Environment Variables)
SECRET_KEY = "GANTI_DENGAN_SECRET_KEY_YANG_SANGAT_PANJANG_DAN_RUMIT"
ALGORITHM = "HS256"
ACCESS_TOKEN_EXPIRE_MINUTES = 60

def verify_password(plain_password: str, hashed_password: str) -> bool:
    """Memverifikasi apakah password plain cocok dengan hash-nya."""
    try:
        return bcrypt.checkpw(plain_password.encode("utf-8"), hashed_password.encode("utf-8"))
    except Exception:
        return False

def get_password_hash(password: str) -> str:
    """Menghasilkan hash bcrypt dari password."""
    salt = bcrypt.gensalt()
    hashed = bcrypt.hashpw(password.encode("utf-8"), salt)
    return hashed.decode("utf-8")

def create_access_token(subject: Union[str, Any], expires_delta: timedelta = None, data: dict = None) -> str:
    """Membuat token akses JWT untuk autentikasi."""
    if expires_delta:
        expire = datetime.utcnow() + expires_delta
    else:
        expire = datetime.utcnow() + timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)
    
    # Payload standar JWT (sub = subject/user_id, exp = expiration)
    to_encode = {"exp": expire, "sub": str(subject)}
    if data:
        to_encode.update(data)
    encoded_jwt = jwt.encode(to_encode, SECRET_KEY, algorithm=ALGORITHM)
    return encoded_jwt

def decode_access_token(token: str) -> str:
    """Mendekode token JWT dan mengembalikan ID Pengguna (subject)."""
    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        user_id: str = payload.get("sub")
        if user_id is None:
            raise ValueError("Token tidak valid: sub tidak ditemukan")
        return user_id
    except JWTError as e:
        logger.warning("Kegagalan decode JWT: %s", str(e))
        raise ValueError("Token kedaluwarsa atau tidak valid")