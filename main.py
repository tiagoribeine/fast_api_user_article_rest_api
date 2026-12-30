import uvicorn
from fastapi import FastAPI

from core.configs import settings
from api.v1.api import api_router

# FastAPI application instance
app = FastAPI(
    title = 'Curso API - Segurança',
)

# Register versioned API routes under the configured prefix
app.include_router(
    api_router,
    prefix=settings.API_V1_STR,
)

# Run the ASGI server with hot-reload when executed directly
if __name__ == "__main__":
    import uvicorn

    uvicorn.run(
        "main:app",
        host="0.0.0.0",
        port=8000,
        log_level="debug",
        reload=True,
    )
