from typing import List, Optional, Any

import sqlalchemy
from fastapi import APIRouter, status, Depends, HTTPException, Response

#Documentação - FastAPI identifica que determinados Endpoints precisam de autenticação
from fastapi.security import OAuth2PasswordBearer, OAuth2PasswordRequestForm
from fastapi.responses import JSONResponse

from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select
from sqlalchemy.exc import IntegrityError

from secao06.models.usuario_model import UsuarioModel

from secao06.schemas.usuario_schema import (
    UsuarioSchemaBase,
    UsuarioSchemaCreate,
    UsuarioSchemaUp,
    UsuarioSchemaArtigos
)

from secao06.core.deps import get_session, get_current_user
from secao06.core.security import gerar_hash_senha
from secao06.core.auth import autenticar, criar_token_acesso

router = APIRouter()

# GET Usuario Logado - Recupera usuário que se autenticou
"""
Através desse endpoint, utiliza-se o get_current_user para retornar os dados do usuário
"""
@router.get(
    '/logado',
    response_model = UsuarioSchemaBase,
)
#Função não assíncrona
def get_logado(
        usuario_logado: UsuarioModel = Depends(get_current_user), #Pega o token de autenticação
):
    return usuario_logado

#POST / Sign up - Endpoint para o usuário criar a conta dele
@router.post(
    '/signup',
    status_code=status.HTTP_201_CREATED,
    response_model = UsuarioSchemaBase,
)
async def post_usuario(
        usuario: UsuarioSchemaCreate, #define os dados que deverão ser passados para a criação da conta
        db: AsyncSession = Depends(get_session),
):
    #Cria uma instancia de usuario apartir do usuario recebido
    novo_usuario: UsuarioModel = UsuarioModel(
        nome = usuario.nome,
        sobrenome = usuario.sobrenome,
        email = usuario.email,
        senha = gerar_hash_senha(usuario.senha),
        eh_admin = usuario.eh_admin,
    )

    async with db as session:
        try:
            session.add(novo_usuario)
            await session.commit()
            return novo_usuario
        except IntegrityError:
            raise HTTPException(
                status_code=status.HTTP_406_NOT_ACCEPTABLE,
                detail = 'Já existe um usuário com este email cadastrado'
            )

# GET ALL Usuarios
@router.get(
    '/',
    response_model = List[UsuarioSchemaBase],
)
async def get_usuarios(
        db: AsyncSession = Depends(get_session),
):
    async with db as session:
        query = select(UsuarioModel)
        result = await session.execute(query)
        usuarios: List[UsuarioSchemaBase] = result.scalars().unique().all()

        return usuarios

# GET Usuario
@router.get(
    '/{usuario_id}',
    response_model = UsuarioSchemaArtigos, #Retorna os usuários com os artigos
    status_code=status.HTTP_200_OK,
)
async def get_usuario(
        usuario_id: int,
        db: AsyncSession = Depends(get_session),
):
    async with db as session:
        query = select(UsuarioModel).filter(UsuarioModel.id == usuario_id)
        result = await session.execute(query)
        usuario: UsuarioSchemaArtigos = result.scalars().unique().one_or_none()

        if usuario:
            return usuario
        else:
            raise HTTPException(
                detail='Usuário não encontrado',
                status_code=status.HTTP_404_NOT_FOUND
            )

# PUT Usuário
@router.put(
    '/{usuario_id}',
    response_model=UsuarioSchemaBase,  # Retorna os usuários com os artigos
    status_code=status.HTTP_202_ACCEPTED,
)
async def put_usuario(
        usuario_id: int,
        usuario: UsuarioSchemaUp,
        db: AsyncSession = Depends(get_session),
):
    async with db as session:
        query = select(UsuarioModel).filter(UsuarioModel.id == usuario_id)
        result = await session.execute(query)
        usuario_up: UsuarioSchemaBase = result.scalars().unique().one_or_none()

        if usuario_up:
            if usuario.nome:
                usuario_up.nome = usuario.nome

            if usuario.sobrenome:
                usuario_up.sobrenome = usuario.sobrenome

            if usuario.email:
                usuario_up.email = usuario.email

            if usuario.eh_admin:
                usuario_up.eh_admin = usuario.eh_admin

            if usuario.senha:
                usuario_up.senha = gerar_hash_senha(usuario.senha)

            await session.commit()

            return usuario_up
        else:
            raise HTTPException(
                detail='Usuário não encontrado',
                status_code=status.HTTP_404_NOT_FOUND
            )

# DELETE Usuario
@router.delete(
    '/{usuario_id}',
    status_code=status.HTTP_204_NO_CONTENT,
)
async def delete_usuario(
        usuario_id: int,
        db: AsyncSession = Depends(get_session),
):
    async with db as session:
        query = select(UsuarioModel).filter(UsuarioModel.id == usuario_id)
        result = await session.execute(query)
        usuario_del:Optional[UsuarioModel] = result.scalars().unique().one_or_none()

        if usuario_del:
            await session.delete(usuario_del)
            await session.commit()

            return Response(
                status_code=status.HTTP_204_NO_CONTENT,
            )

        else:
            raise HTTPException(
                detail='Usuário não encontrado',
                status_code=status.HTTP_404_NOT_FOUND
            )

# POST / Login
@router.post('/login')
async def login(
    form_data: OAuth2PasswordRequestForm = Depends(),
    db: AsyncSession = Depends(get_session),
):
    usuario = await autenticar(
        email=form_data.username,
        senha=form_data.password,
        db=db,
    )

    if not usuario:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail='Dados de acesso incorretos',
        )

    return {
        'access_token': criar_token_acesso(sub=str(usuario.id)),
        'token_type': 'bearer',
    }




