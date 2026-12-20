from contextlib import asynccontextmanager

import structlog
from fastapi import FastAPI

from app.api.routers import accounts, tweets
from app.core.config import settings
from app.core.exceptions import AppExceptionHandler
from app.core.log import setup_logging
from app.core.middleware import RequestLoggingMiddleware
from app.providers.factory import create_provider

logger = structlog.get_logger(__name__)


@asynccontextmanager
async def lifespan(app: FastAPI):
    setup_logging(settings.log_level)
    logger.info("startup", provider=settings.provider)
    origin = settings.twitter_compat_origin
    provider = create_provider(
        settings.provider,
        settings.twitter_compat_key.strip() if origin else settings.twitter_api_key,
        base_url=str(origin) if origin else None,
    )
    app.state.provider = provider
    yield
    close = getattr(provider, "aclose", None)
    if callable(close):
        await close()
    logger.info("shutdown")


app = FastAPI(title="Twitter/X Microservice", version="0.1.0", lifespan=lifespan)

app.add_middleware(RequestLoggingMiddleware)
app.include_router(accounts.router)
app.include_router(tweets.router)
AppExceptionHandler().register(app)


@app.get("/health", tags=["health"])
async def health() -> dict:
    return {"status": "ok", "provider": settings.provider}
