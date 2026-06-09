from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=False,
    )

    twitter_api_key: str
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

    def get_predefined_usernames(self) -> list[str]:
        return [u.strip() for u in self.predefined_usernames.split(",") if u.strip()]


settings = Settings()
