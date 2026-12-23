"""
Modelo ORM de Artigo (`artigo.py`).

Representa a tabela 'artigo' no banco de dados e estabelece o relacionamento
com o modelo de usuário ('UsuarioModel') que criou o artigo.
"""

from sqlalchemy import Column, ForeignKey, Integer, String
from sqlalchemy.orm import relationship

from core.configs import settings

class ArtigoModel(settings.DBBaseModel):

    # Nome da tabela no banco de dados
    __tablename__ = "artigo"

    # Chave primária numérica auto-incrementada
    id = Column(Integer, primary_key=True, autoincrement=True)

    # Colunas de texto limitadas a 256 caracteres
    titulo = Column(String(256))
    descricao = Column(String(256))
    url_fonte = Column(String(256))

    # Chave estrangeira apontando para a coluna 'id' da tabela 'usuario'.
    # Garante integridade referencial no banco (um artigo pertence a um usuário).
    usuario_id = Column(Integer, ForeignKey("usuarios.id"))

    # Relacionamento ORM (lado "muitos" -> "um" usuário criador):
    # - "UsuarioModel": classe alvo do relacionamento (resolvida como string para evitar import circular).
    # - back_populates='artigos': espelha o atributo 'artigos' definido em UsuarioModel.
    # - lazy='joined': faz JOIN automático ao carregar ArtigoModel para já trazer 'criador'.
    criador = relationship("UsuarioModel", back_populates="artigos", lazy="joined")