"""
Schemas Pydantic de Usuário (`usuario_schema.py`).

Define os contratos de entrada e saída da API para operações com usuários,
separando leitura básica, criação (com senha), exibição com artigos e atualização.
"""

from typing import List, Optional

from pydantic import BaseModel, EmailStr

# Importa o schema de saída de artigo para compor o usuário com seus artigos.
from secao06.schemas.artigo_schema import ArtigoSchema

class UsuarioSchemaBase(BaseModel):
    """
    Schema base com os campos comuns de usuário sem expor 'senha' nem 'artigos'.
    Adequado para respostas simples (ex.: listar/buscar usuários sem hash de senha).
    """

    id: Optional[int] = None
    nome: str
    sobrenome: str
    # Valida automaticamente se o valor é um e-mail com formato válido
    email: EmailStr
    eh_admin: bool = False

    class Config:
        from_attributes = True


class UsuarioSchemaCreate(UsuarioSchemaBase):
    """
    Schema usado na criação de usuário (POST /signup ou /usuarios).
    Adiciona 'senha' em texto puro na entrada para gerar o hash no backend.
    (Em rotas de criação, o response_model deve usar UsuarioSchemaBase para não devolver a senha.)
    """
    senha: str


class UsuarioSchemaArtigos(UsuarioSchemaBase):
    """
    Estende UsuarioSchemaBase incluindo a lista de artigos associados ao usuário.
    """
    artigos: Optional[List[ArtigoSchema]] = None


class UsuarioSchemaUp(UsuarioSchemaBase):
    """
    Schema para atualização (PUT/PATCH) onde todos os campos são opcionais.
    """
    nome: Optional[str] = None
    sobrenome: Optional[str] = None
    email: Optional[EmailStr] = None
    senha: Optional[str] = None
    eh_admin: Optional[bool] = None