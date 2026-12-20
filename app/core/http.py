import asyncio

import httpx
import structlog
from aiolimiter import AsyncLimiter
from tenacity import (
    RetryCallState,
    retry,
    retry_if_exception_type,
    stop_after_attempt,
    wait_exponential,
)

from app.core.config import settings
from app.core.exceptions import ProviderError, RateLimitError, UpstreamError

logger = structlog.get_logger(__name__)

_RETRYABLE = (
    RateLimitError,
    UpstreamError,
    httpx.TimeoutException,
    httpx.NetworkError,
)

_limiters: dict[asyncio.AbstractEventLoop, AsyncLimiter] = {}


def _get_rate_limiter() -> AsyncLimiter:
    loop = asyncio.get_running_loop()
    limiter = _limiters.get(loop)
    if limiter is None:
        limiter = AsyncLimiter(
            settings.rate_limit_max_rate, settings.rate_limit_time_period
        )
        _limiters[loop] = limiter
    return limiter


def _wait_strategy(retry_state: RetryCallState) -> float:
    exc = retry_state.outcome.exception() if retry_state.outcome else None
    if isinstance(exc, RateLimitError) and exc.retry_after is not None:
        return exc.retry_after
    return wait_exponential(
        min=settings.http_retry_min_wait, max=settings.http_retry_max_wait
    )(retry_state)


class HttpClient:
    def __init__(self, api_key: str, base_url: str) -> None:
        self._client = httpx.AsyncClient(
            base_url=base_url,
            headers={"X-API-Key": api_key},
            timeout=settings.http_timeout,
        )

    @retry(
        retry=retry_if_exception_type(_RETRYABLE),
        stop=stop_after_attempt(settings.http_max_retries),
        wait=_wait_strategy,
        reraise=True,
    )
    async def get(self, path: str, params: dict | None = None) -> dict:
        async with _get_rate_limiter():
            logger.debug("http.request", path=path, params=params)
            response = await self._client.get(path, params=params)
        logger.debug("http.response", path=path, status_code=response.status_code)
        self._raise_for_status(response, path)
        return response.json()  # type: ignore[no-any-return]

    @staticmethod
    def _raise_for_status(response: httpx.Response, path: str) -> None:
        if response.status_code == 410:
            raise ProviderError("Upstream endpoint retired (HTTP 410). Check the provider settings.")
        if response.status_code == 429:
            retry_after = int(response.headers.get("Retry-After", "5"))
            logger.warning("rate_limit", path=path, retry_after=retry_after)
            raise RateLimitError(retry_after=retry_after)
        if response.status_code >= 500:
            raise UpstreamError(
                f"Upstream error {response.status_code}: {response.text[:200]}",
                status_code=response.status_code,
            )
        response.raise_for_status()

    async def aclose(self) -> None:
        await self._client.aclose()
