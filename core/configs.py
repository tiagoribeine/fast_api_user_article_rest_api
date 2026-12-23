from typing import List

# BaseSettings lê variáveis de ambiente / .env automaticamente e valida os tipos

from typing import ClassVar
from sqlalchemy.orm import declarative_base
from pydantic_settings import BaseSettings, SettingsConfigDict
from pathlib import Path

# Cria a base declarativa para modelos ORM tradicionais do SQLAlchemy
from sqlalchemy.ext.declarative import declarative_base

ENV_PATH = Path(__file__).resolve().parent.parent / ".env"

class Settings(BaseSettings):
    # Prefixo padrão das rotas da API v1
    API_V1_STR: str = "/api/v1"

    # URL de conexão do banco; pode ser sobrescrita via variável de ambiente DB_URL
    DB_URL: str

    # Base declarativa do SQLAlchemy (útil se houver models fora do SQLModel)
    DBBaseModel: ClassVar[type] = declarative_base()

    """
    Gera um segredo aleatório forte (256 bits / 32 bytes) em formato seguro para URL:

    import secrets
    token: str = secrets.token_urlsafe(32)
    """

    # Chave secreta usada para assinar e verificar JWTs.
    # Em produção, NUNCA deixe um segredo fixo no código-fonte.
    JWT_SECRET: str

    # Algoritmo simétrico (HMAC-SHA256): usa a mesma JWT_SECRET para assinar e validar
    ALGORITHM: str = "HS256"

    # Tempo de expiração do token em minutos (60s/h * 24h * 7 dias = 1 semana)
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 60 * 24 * 7

    model_config = SettingsConfigDict(
        env_file=ENV_PATH,
        env_file_encoding="utf-8",
        extra="ignore",
    )


# Instância única de configuração importada pelo restante do projeto
settings: Settings = Settings()