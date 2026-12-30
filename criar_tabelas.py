import asyncio

from core.configs import settings
from core.database import engine


async def create_tables() -> None:
    import models.__all_models  # noqa: F401

    async with engine.begin() as conn:
        if settings.RESET_DB:
            print("RESET_DB=True: removendo tabelas existentes...")
            await conn.run_sync(settings.DBBaseModel.metadata.drop_all)

        await conn.run_sync(settings.DBBaseModel.metadata.create_all)

    print("Tabelas verificadas/criadas com sucesso.")


if __name__ == "__main__":
    asyncio.run(create_tables())
