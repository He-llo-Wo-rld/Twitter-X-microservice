from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse


class AppError(Exception):
    error_code = "app_error"
    status_code = 500

    def to_payload(self) -> dict:
        return {"error": self.error_code, "detail": str(self)}


class InputValidationError(AppError):
    error_code = "validation_error"
    status_code = 422


class ProviderError(AppError):
    error_code = "provider_error"
    status_code = 502

    def __init__(self, message: str, status_code: int | None = None) -> None:
        super().__init__(message)
        if status_code is not None:
            self.status_code = status_code

    def to_payload(self) -> dict:
        return {"error": self.error_code, "detail": str(self)}


class RateLimitError(ProviderError):
    error_code = "rate_limit_exceeded"
    status_code = 429

    def __init__(self, retry_after: int | None = None) -> None:
        super().__init__("Rate limit exceeded")
        self.retry_after = retry_after

    def to_payload(self) -> dict:
        return {**super().to_payload(), "retry_after": self.retry_after}


class NotFoundError(ProviderError):
    error_code = "not_found"
    status_code = 404

    def __init__(self, resource: str) -> None:
        super().__init__(f"{resource} not found")


class UpstreamError(ProviderError):
    pass


class AppExceptionHandler:
    def register(self, app: FastAPI) -> None:
        app.add_exception_handler(AppError, self.handle)

    async def handle(self, request: Request, exc: AppError) -> JSONResponse:
        return JSONResponse(status_code=exc.status_code, content=exc.to_payload())
