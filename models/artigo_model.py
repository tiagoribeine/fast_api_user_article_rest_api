"""
Article ORM model (`artigo.py`).

Represents the 'artigo' table in the database and establishes the relationship
with the user model ('UsuarioModel') that created the article.
"""

from sqlalchemy import Column, ForeignKey, Integer, String
from sqlalchemy.orm import relationship

from core.configs import settings

class ArtigoModel(settings.DBBaseModel):

    # Table name in the database
    __tablename__ = "artigo"

    # Auto-incremented numeric primary key
    id = Column(Integer, primary_key=True, autoincrement=True)

    # Text columns limited to 256 characters
    titulo = Column(String(256))
    descricao = Column(String(256))
    url_fonte = Column(String(256))

    # Foreign key referencing the 'id' column of the 'usuarios' table.
    # Enforces referential integrity in the database (an article belongs to a user).
    usuario_id = Column(Integer, ForeignKey("usuarios.id"))

    # ORM relationship (many-to-one with the creator user):
    # - "UsuarioModel": target relationship class (resolved as a string to avoid circular imports).
    # - back_populates='artigos': mirrors the 'artigos' attribute defined on UsuarioModel.
    # - lazy='joined': performs an automatic JOIN when loading ArtigoModel to eagerly fetch 'criador'.
    criador = relationship("UsuarioModel", back_populates="artigos", lazy="joined")
