"""
Dependências de sessão de banco e autenticação de usuário (FastAPI Depends).

Responsabilidades deste script:
- Define TokenData para representar os dados extraídos do payload do JWT.
- Fornece get_session(), um generator assíncrono que abre e fecha a AsyncSession por requisição.
- Fornece get_current_user(), que lê o Bearer token, valida assinatura/expiração do JWT,
  busca o usuário no banco e retorna a instância autenticada (ou lança 401 Unauthorized).
"""

from typing import AsyncGenerator, Optional

from fastapi import Depends, HTTPException, status
from jose import JWTError, jwt
from pydantic import BaseModel
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select

from secao06.core.auth import oauth2_schema
from secao06.core.configs import settings
from secao06.core.database import session
from secao06.models.usuario_model import UsuarioModel


class TokenData(BaseModel):
    """Schema auxiliar para armazenar o identificador ('sub') extraído do token."""

    username: Optional[str] = None


async def get_session() -> AsyncGenerator[AsyncSession, None]:
    """
    Cria uma sessão assíncrona do SQLAlchemy para a requisição e garante o fechamento
    ao final, mesmo se ocorrer exceção durante o processamento da rota.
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
    Decodifica e valida o JWT recebido, localiza o usuário correspondente no banco
    e retorna o objeto UsuarioModel. Em qualquer falha de validação, retorna HTTP 401.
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
