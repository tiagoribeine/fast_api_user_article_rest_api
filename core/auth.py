"""
Módulo de autenticação e emissão de tokens JWT.

Responsabilidades deste script:
- Configura o esquema OAuth2PasswordBearer apontando para o endpoint de login.
- Autentica usuários verificando e-mail no banco e hash da senha via bcrypt.
- Gera tokens JWT assinados (com claims padrão como 'exp', 'iat', 'sub' e 'type').
"""

from datetime import datetime, timedelta
from typing import Optional

from fastapi.security import OAuth2PasswordBearer
from jose import jwt
from pydantic import EmailStr  # Importado mas não utilizado diretamente neste arquivo
from pytz import timezone
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select

from secao06.core.configs import settings
from secao06.core.security import verificar_senha

from secao06.models.usuario_model import UsuarioModel

# Define o esquema OAuth2 Password Flow e informa ao FastAPI / Swagger / OpenAPI
# qual URL gera o token de acesso.
oauth2_schema = OAuth2PasswordBearer(
    tokenUrl=f"{settings.API_V1_STR}/usuarios/login",
)

async def autenticar(
    email: str,
    senha: str,
    db: AsyncSession,
) -> Optional[UsuarioModel]:
    """
    Busca um usuário pelo e-mail e valida a senha informada contra o hash salvo.

    Retorna a instância de UsuarioModel se as credenciais forem válidas,
    ou None caso o usuário não exista ou a senha esteja incorreta.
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
    # Referência da RFC 7519 sobre claims registradas em JWT (ex.: exp, iat, sub):
    # https://datatracker.ietf.org/doc/html/rfc7519#section-4.1.3
    tipo_token: str,
    tempo_vida: timedelta,
    sub: str,
) -> str:
    """
    Função auxiliar interna para montar o payload e assinar um token JWT.

    :param tipo_token: Identificador do propósito do token (ex.: 'access_token').
    :param tempo_vida: Duração (timedelta) até a expiração do token.
    :param sub: Subject (identificador principal do dono do token, ex.: ID do usuário).
    """
    payload: dict = {}
    sp = timezone("America/Sao_Paulo")
    agora = datetime.now(tz=sp)
    expira = agora + tempo_vida

    payload["type"] = tipo_token
    payload["exp"] = expira  # Data/hora de expiração do token
    payload["iat"] = agora  # Issued At: momento em que o token foi emitido
    payload["sub"] = str(sub)  # Subject padronizado como string

    return jwt.encode(
        payload,
        settings.JWT_SECRET,
        algorithm=settings.ALGORITHM,
    )


def criar_token_acesso(sub: str) -> str:
    """
    Gera um JWT de acesso ('access_token') com o tempo de expiração configurado
    em settings.ACCESS_TOKEN_EXPIRE_MINUTES.

    Mais detalhes sobre JWT em: https://jwt.io
    """
    return _criar_token(
        tipo_token="access_token",
        tempo_vida=timedelta(minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES),
        sub=sub,
    )