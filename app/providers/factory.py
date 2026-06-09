from app.domain.ports import SocialDataProvider
from app.providers.twitterapi_io.provider import TwitterApiIoProvider

_AVAILABLE = ["twitterapi_io"]


def create_provider(provider_name: str, api_key: str) -> SocialDataProvider:
    if provider_name == "twitterapi_io":
        return TwitterApiIoProvider(api_key=api_key)

    raise ValueError(f"Unknown provider: {provider_name!r}. Available: {_AVAILABLE}")
