import httpx
import pytest
import respx
from pydantic import ValidationError

from app.core.config import Settings
from app.core.exceptions import ProviderError
from app.domain.models import Page
from app.main import app, lifespan
from app.providers.twitterapi_io.provider import TwitterApiIoProvider


@pytest.mark.parametrize(
    ("origin", "key"),
    [
        (None, "separate"),
        ("https://read.example", ""),
        ("http://read.example", "separate"),
        ("https://read.example/path", "separate"),
        ("https://user@read.example", "separate"),
    ],
)
def test_unpaired_or_unsafe_settings(origin, key):
    with pytest.raises(ValidationError):
        Settings(twitter_api_key="legacy", twitter_compat_origin=origin, twitter_compat_key=key)


@respx.mock
async def test_lifespan_pairs_host_and_key(monkeypatch):
    config = Settings(
        twitter_api_key="legacy",
        twitter_compat_origin="https://read.example",
        twitter_compat_key="separate",
    )
    monkeypatch.setattr("app.main.settings", config)
    route = respx.get("https://read.example/twitter/user/last_tweets").mock(
        return_value=httpx.Response(200, json={
            "data": {"tweets": [{"id": "123", "text": "example"}]},
            "has_next_page": True, "next_cursor": "next",
        })
    )
    async with lifespan(app):
        page = await app.state.provider.get_account_posts(
            "alice", include_replies=False, page=Page(cursor="a+/=")
        )
    request = route.calls[0].request
    assert request.headers["x-api-key"] == "separate"
    assert request.url.params["includeReplies"] == "false"
    assert request.url.params["cursor"] == "a+/="
    assert page.items[0].id == "123"
    assert page.next_cursor == "next"


@respx.mock
async def test_retired_search_is_not_retried():
    route = respx.get("https://api.twitterapi.io/twitter/tweet/advanced_search").mock(
        return_value=httpx.Response(410, json={"code": "service_discontinued"})
    )
    provider = TwitterApiIoProvider("legacy")
    try:
        with pytest.raises(ProviderError, match="410"):
            await provider.search_tweets("example")
        assert route.call_count == 1
    finally:
        await provider.aclose()
