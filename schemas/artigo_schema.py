"""
Schema Pydantic de Artigo (`artigo_schema.py`).

Define o formato dos dados de entrada e saída da API relacionados a artigos,
validando tipos (como URL válida com HttpUrl) e permitindo conversão a partir
de instâncias do modelo ORM (`ArtigoModel`).
"""

from typing import Optional
from pydantic import BaseModel, HttpUrl

# Mantido comentado para evitar import circular entre schemas e models.
# from models.usuario_model import UsuarioModel


class ArtigoSchema(BaseModel):
    # Opcional na criação (geralmente gerado pelo banco) e presente nas respostas
    id: Optional[int] = None

    # Campos obrigatórios na validação do schema
    titulo: str
    descricao: str
    url_fonte: HttpUrl

    # Opcional no payload de entrada (pode ser preenchido no backend a partir do usuário autenticado)
    usuario_id: Optional[int] = None

    class Config:
        """
         Permite que o Pydantic leia atributos de objetos ORM (ex.: model.titulo)
         além de dicionários.
         Nota: no Pydantic v2, o equivalente é `from_attributes = True`.
        """
        from_attributes = True