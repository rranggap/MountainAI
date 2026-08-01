import logging
from fastapi import Depends, HTTPException, status
from fastapi.security import OAuth2PasswordBearer
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select

from backend.core.security import decode_access_token
from backend.database.database import get_db
from backend.models.user import User

logger = logging.getLogger("mountainai.deps")

# FastAPI akan otomatis tahu bahwa token didapat dari endpoint "/api/v1/auth/login"
# (Ini sangat berguna untuk integrasi otomatis dengan Swagger UI)
oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/api/v1/auth/login")

async def get_current_user(
    token: str = Depends(oauth2_scheme),
    db: AsyncSession = Depends(get_db)
):
    """
    Dependency untuk mengekstrak, memvalidasi JWT, dan mengambil data user dari database.
    """
    credentials_exception = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Kredensial tidak valid atau token telah kedaluwarsa.",
        headers={"WWW-Authenticate": "Bearer"},
    )
    
    try:
        # Gunakan fungsi decode dari security.py
        user_id = decode_access_token(token)
    except ValueError as e:
        logger.warning("Akses ditolak: %s", str(e))
        raise credentials_exception

    # --- LOGIKA DATABASE ---
    try:
        stmt = select(User).where(User.id == int(user_id) if user_id.isdigit() else User.id == user_id)
        result = await db.execute(stmt)
        user = result.scalars().first()
    except Exception as e:
        logger.error("Error query database get_current_user: %s", str(e))
        raise credentials_exception
    
    if user is None:
        raise credentials_exception
    return user