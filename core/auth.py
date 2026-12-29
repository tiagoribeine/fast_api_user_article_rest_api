"""
Authentication and JWT token issuance module.

Responsibilities of this script:
- Configures the OAuth2PasswordBearer scheme pointing to the login endpoint.
- Authenticates users by checking the email in the database and verifying the password hash via bcrypt.
- Generates signed JWT tokens (with standard claims such as 'exp', 'iat', 'sub', and 'type').
"""

from datetime import datetime, timedelta
from typing import Optional

from fastapi.security import OAuth2PasswordBearer
from jose import jwt
from pydantic import EmailStr  # Imported but not used directly in this file
from pytz import timezone
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select

from core.configs import settings
from core.security import verificar_senha
from models.usuario_model import UsuarioModel

# Defines the OAuth2 Password Flow scheme and tells FastAPI / Swagger / OpenAPI
# which URL issues the access token.
oauth2_schema = OAuth2PasswordBearer(
    tokenUrl=f"{settings.API_V1_STR}/usuarios/login",
)

async def autenticar(
    email: str,
    senha: str,
    db: AsyncSession,
) -> Optional[UsuarioModel]:
    """
    Looks up a user by email and validates the provided password against the stored hash.

    Returns the UsuarioModel instance if the credentials are valid,
    or None if the user does not exist or the password is incorrect.
    """
    async with db as session:
        query = select(UsuarioModel).filter(UsuarioModel.email == email)
        result = await session.execute(query)
        usuario: UsuarioModel = result.scalars().unique().one_or_none()

        if not usuario:
            return None

        if not verificar_senha(senha, usuario.senha):
            return None

        return usuario


def _criar_token(
    # RFC 7519 reference for registered JWT claims (e.g., exp, iat, sub):
    # https://datatracker.ietf.org/doc/html/rfc7519#section-4.1.3
    tipo_token: str,
    tempo_vida: timedelta,
    sub: str,
) -> str:
    """
    Internal helper function to build the payload and sign a JWT token.

    :param tipo_token: Identifier for the token purpose (e.g., 'access_token').
    :param tempo_vida: Duration (timedelta) until the token expires.
    :param sub: Subject (main identifier of the token owner, e.g., user ID).
    """
    payload: dict = {}
    sp = timezone("America/Sao_Paulo")
    agora = datetime.now(tz=sp)
    expira = agora + tempo_vida

    payload["type"] = tipo_token
    payload["exp"] = expira  # Token expiration timestamp
    payload["iat"] = agora  # Issued At: timestamp when the token was issued
    payload["sub"] = str(sub)  # Subject normalized as a string

    return jwt.encode(
        payload,
        settings.JWT_SECRET,
        algorithm=settings.ALGORITHM,
    )


def criar_token_acesso(sub: str) -> str:
    """
    Generates an access JWT ('access_token') with the expiration lifetime configured
    in settings.ACCESS_TOKEN_EXPIRE_MINUTES.

    More details about JWT at: https://jwt.io
    """
    return _criar_token(
        tipo_token="access_token",
        tempo_vida=timedelta(minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES),
        sub=sub,
    )
