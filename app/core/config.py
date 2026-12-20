from typing import Self

from pydantic import Field, HttpUrl, model_validator
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=False,
        hide_input_in_errors=True,
    )

    twitter_api_key: str = Field(default="", repr=False)
    twitter_compat_origin: HttpUrl | None = None
    twitter_compat_key: str = Field(default="", repr=False)
    provider: str = "twitterapi_io"

    http_timeout: float = 30.0
    http_max_retries: int = 3
    http_retry_min_wait: float = 1.0
    http_retry_max_wait: float = 10.0

    # Free plan allows 1 request per 5 seconds.
    rate_limit_max_rate: float = 1.0
    rate_limit_time_period: float = 5.0

    log_level: str = "INFO"
    debug: bool = False

    predefined_usernames: str = "elonmusk,realDonaldTrump"

    @model_validator(mode="after")
    def validate_credentials(self) -> Self:
        origin = self.twitter_compat_origin
        if bool(origin) != bool(self.twitter_compat_key.strip()):
            raise ValueError("Set TWITTER_COMPAT_ORIGIN and TWITTER_COMPAT_KEY together")
        if origin is None:
            if not self.twitter_api_key.strip():
                raise ValueError("Missing TWITTER_API_KEY or compatible provider settings")
        elif (
            origin.scheme != "https"
            or origin.username
            or origin.password
            or origin.path != "/"
            or origin.query is not None
            or origin.fragment is not None
        ):
            raise ValueError("TWITTER_COMPAT_ORIGIN must be a bare HTTPS origin")
        return self

    def get_predefined_usernames(self) -> list[str]:
        return [u.strip() for u in self.predefined_usernames.split(",") if u.strip()]


settings = Settings()
