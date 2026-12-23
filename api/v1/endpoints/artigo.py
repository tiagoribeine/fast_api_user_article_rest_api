from typing import List
from fastapi import APIRouter, status, Depends, HTTPException, Response
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select

from secao06.models.artigo_model import ArtigoModel
from secao06.models.usuario_model import UsuarioModel
from secao06.schemas.artigo_schema import ArtigoSchema
from secao06.core.deps import get_session, get_current_user
from secao06.models import usuario_model

router = APIRouter()

# POST Artigo
#Usuario não pode postar um artigo se ele não existir, por isso o usuário irá informar um Token de Acesso
@router.post(
    '/',
    status_code=status.HTTP_201_CREATED,
    response_model=ArtigoSchema,
)
async def post_artigo(
        artigo: ArtigoSchema,
        usuario_logado: UsuarioModel = Depends(get_current_user), #Pega o usuário que está atualmente logado
        db: AsyncSession = Depends(get_session),
):
    novo_artigo: ArtigoModel = ArtigoModel(
        titulo = artigo.titulo,
        descricao = artigo.descricao,
        url_fonte = str(artigo.url_fonte),
        usuario_id = usuario_logado.id
    )

    db.add(novo_artigo)
    await db.commit()

    return novo_artigo

# GET Artigos - Sem necessidade de autenticação, pois consultas são sempre Safe
@router.get(
    '/',
    response_model= List[ArtigoSchema],
)
async def get_artigos(
        db: AsyncSession = Depends(get_session),
):
    async with db as session:
        query = select(ArtigoModel)
        result = await session.execute(query)
        artigos: List[ArtigoModel] = result.scalars().unique().all()

        return artigos

#GET Artigo
@router.get(
    '/{artigo_id}',
    response_model= ArtigoSchema,
    status_code=status.HTTP_200_OK,
)
async def get_artigo(
        artigo_id: int,
        db: AsyncSession = Depends(get_session),
):
    async with db as session:
        query = select(ArtigoModel).filter(ArtigoModel.id == artigo_id)
        result = await session.execute(query)
        artigo: ArtigoModel = result.scalars().unique().one_or_none()

        if artigo:
            return artigo

        else:
            raise HTTPException(
                detail='Artigo não encontrado',
                status_code=status.HTTP_404_NOT_FOUND,
            )

# PUT Artigo
@router.put(
    '/{artigo_id}',
    response_model= ArtigoSchema,
    status_code=status.HTTP_202_ACCEPTED,
)
async def put_artigo(
        artigo_id: int,
        artigo: ArtigoSchema,
        db: AsyncSession = Depends(get_session),
        usuario_logado: usuario_model = Depends(get_current_user) #Define se o usuário precisa ou não de autenticação para realizar a operação
):
    async with db as session:
        query = select(ArtigoModel).filter(ArtigoModel.id == artigo_id)
        result = await session.execute(query)
        artigo_up: ArtigoModel = result.scalars().unique().one_or_none()

        if artigo_up:
            if artigo.titulo == artigo.titulo:
                artigo_up.titulo = artigo.titulo

            if artigo.descricao:
                artigo_up.descricao = artigo.descricao

            if artigo.url_fonte:
                artigo_up.url_fonte = str(artigo.url_fonte)

            if usuario_logado.id != artigo_up.usuario_id:
                artigo_up.usuario_id = usuario_logado.id

            await session.commit()
            return artigo_up

        else:
            raise HTTPException(
                detail='Artigo não encontrado',
                status_code=status.HTTP_404_NOT_FOUND,
            )

# DELETE Artigo
@router.delete(
    '/{artigo_id}',
    status_code=status.HTTP_204_NO_CONTENT,
)
async def delete_artigo(
        artigo_id: int,
        db: AsyncSession = Depends(get_session),
        usuario_logado: usuario_model = Depends(get_current_user)
):
    async with db as session:
        query = select(ArtigoModel) \
            .filter(ArtigoModel.id == artigo_id) \
            .filter(ArtigoModel.usuario_id == usuario_logado.id) #Garante que apenas o criador do artigo possa deleta-lo

        result = await session.execute(query)
        artigo_del: ArtigoModel = result.scalars().unique().one_or_none()

        if artigo_del:
            await session.delete(artigo_del)
            await session.commit()

            return Response(status_code=status.HTTP_204_NO_CONTENT)

        else:
            raise HTTPException(
                detail='Artigo não encontrado',
                status_code=status.HTTP_404_NOT_FOUND,
            )

    return Response(status_code=status.HTTP_204_NO_CONTENT)
