"""
Database session and user authentication dependencies (FastAPI Depends).

Responsibilities of this script:
- Define TokenData to represent the data extracted from the JWT payload.
- Provide get_session(), an async generator that opens and closes an AsyncSession per request.
- Provide get_current_user(), which reads the Bearer token, validates JWT signature/expiration,
  queries the database for the user, and returns the authenticated instance (or raises 401 Unauthorized).
"""

from typing import AsyncGenerator, Optional

from fastapi import Depends, HTTPException, status
from jose import JWTError, jwt
from pydantic import BaseModel
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select

from core.auth import oauth2_schema
from core.configs import settings
from core.database import session
from models.usuario_model import UsuarioModel


class TokenData(BaseModel):
    """Helper schema to store the identifier ('sub') extracted from the token."""

    username: Optional[str] = None


async def get_session() -> AsyncGenerator[AsyncSession, None]:
    """
    Creates an asynchronous SQLAlchemy session for the request and ensures it is closed
    at the end, even if an exception occurs while processing the route.
    """
    db_session: AsyncSession = session()
    try:
        yield db_session
    finally:
        await db_session.close()


async def get_current_user(
    db: AsyncSession = Depends(get_session),
    token: str = Depends(oauth2_schema),
) -> UsuarioModel:
    """
    Decodes and validates the incoming JWT, locates the corresponding user in the database,
    and returns the UsuarioModel object. On any validation failure, returns HTTP 401.
    """
    credential_exception = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Não foi possível autenticar a credencial.",
        headers={"WWW-Authenticate": "Bearer"},
    )

    try:
        payload = jwt.decode(
            token,
            settings.JWT_SECRET,
            algorithms=[settings.ALGORITHM],
            options={"verify_aud": False},
        )
        sub: Optional[str] = payload.get("sub")
        if sub is None:
            raise credential_exception

        token_data = TokenData(username=str(sub))
        user_id = int(token_data.username)
    except (JWTError, ValueError):
        raise credential_exception

    query = select(UsuarioModel).filter(UsuarioModel.id == user_id)
    result = await db.execute(query)
    usuario: Optional[UsuarioModel] = result.scalars().unique().one_or_none()

    if usuario is None:
        raise credential_exception

    return usuario
