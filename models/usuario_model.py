"""
Modelo ORM de Usuário (`usuario_model.py`).

Representa a tabela 'usuarios' no banco de dados e estabelece o relacionamento
um-para-muitos com 'ArtigoModel' (os artigos criados pelo usuário).
"""

# Importa os tipos de coluna e a classe Column do SQLAlchemy
from sqlalchemy import Boolean, Column, Integer, String

# Importa 'relationship' para mapear a navegação entre objetos Python no ORM
# (não cria coluna no banco; usa a ForeignKey definida no lado "muitos", em ArtigoModel)
from sqlalchemy.orm import relationship

# Importa a classe base declarativa (DBBaseModel) configurada em core/configs.py
from core.configs import settings


class UsuarioModel(settings.DBBaseModel):
    #Define o nome real da tabela no banco de dados.
    __tablename__ = "usuarios"

    # Chave primária numérica com auto-incremento gerenciado pelo banco
    id = Column(Integer, primary_key=True, autoincrement=True)

    # Dados pessoais opcionais (aceitam NULL no banco)
    nome = Column(String(256), nullable=True)
    sobrenome = Column(String(256), nullable=True)

    # E-mail de login:
    # - index=True: cria índice no banco para acelerar buscas (ex.: no SELECT de autenticação)
    # - nullable=False: campo obrigatório
    # - unique=True: impede dois usuários com o mesmo e-mail
    email = Column(String(256), index=True, nullable=False, unique=True)

    # Hash da senha gerado pelo bcrypt (nunca armazene a senha em texto puro).
    # O tamanho 256 comporta com folga o hash de ~60 caracteres do bcrypt.
    senha = Column(String(256), nullable=False)

    # Flag de permissão administrativa; default=False garante o princípio do menor privilégio
    eh_admin = Column(Boolean, default=False)

    # Relacionamento ORM (1 Usuário -> N Artigos):
    # - "ArtigoModel": nome da classe alvo como string (evita import circular entre models).
    # - cascade="all, delete-orphan": se o usuário for deletado na sessão ORM, seus artigos
    #   também são removidos; se um artigo for desvinculado da lista 'usuario.artigos', ele é apagado.
    #   (Corrigido de 'cascada=' para 'cascade=', que é o parâmetro válido do SQLAlchemy).
    # - back_populates="criador": sincroniza este atributo com 'ArtigoModel.criador'.
    # - uselist=True: garante que 'usuario.artigos' seja tratado como uma lista (1:N).
    # - lazy="joined": carrega os artigos automaticamente via LEFT OUTER JOIN ao buscar o usuário.
    artigos = relationship(
        "ArtigoModel",
        cascade="all, delete-orphan",
        back_populates="criador",
        uselist=True,
        lazy="joined",
    )