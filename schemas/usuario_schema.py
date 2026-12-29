"""
Pydantic schemas for User (`usuario_schema.py`).

Defines the API input and output contracts for user operations,
separating basic reads, creation (with password), display with articles, and updates.
"""

from typing import List, Optional

from pydantic import BaseModel, EmailStr

# Imports the article output schema to compose the user with their articles.
from schemas.artigo_schema import ArtigoSchema

class UsuarioSchemaBase(BaseModel):
    """
    Base schema with common user fields without exposing 'senha' or 'artigos'.
    Suitable for simple responses (e.g., listing/fetching users without password hashes).
    """

    id: Optional[int] = None
    nome: str
    sobrenome: str
    # Automatically validates that the value is a properly formatted email address
    email: EmailStr
    eh_admin: bool = False

    class Config:
        from_attributes = True


class UsuarioSchemaCreate(UsuarioSchemaBase):
    """
    Schema used when creating a user (POST /signup or /usuarios).
    Adds plain-text 'senha' on input so the backend can generate the hash.
    (In creation routes, response_model should use UsuarioSchemaBase to avoid returning the password.)
    """
    senha: str


class UsuarioSchemaArtigos(UsuarioSchemaBase):
    """
    Extends UsuarioSchemaBase by including the list of articles associated with the user.
    """
    artigos: Optional[List[ArtigoSchema]] = None


class UsuarioSchemaUp(UsuarioSchemaBase):
    """
    Schema for updates (PUT/PATCH) where all fields are optional.
    """
    nome: Optional[str] = None
    sobrenome: Optional[str] = None
    email: Optional[EmailStr] = None
    senha: Optional[str] = None
    eh_admin: Optional[bool] = None
