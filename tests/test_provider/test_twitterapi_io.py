import httpx
import pytest
import respx

from app.core.exceptions import ProviderError
from app.domain.models import Page, TweetSearchFilters
from app.providers.twitterapi_io.provider import TwitterApiIoProvider

BASE = "https://api.twitterapi.io"


@pytest.fixture
def provider() -> TwitterApiIoProvider:
    return TwitterApiIoProvider(api_key="test_key")


# ── get_accounts_by_usernames ──────────────────────────────────────────────────


@respx.mock
async def test_get_accounts_by_usernames(provider):
    respx.get(f"{BASE}/twitter/user/info").mock(
        return_value=httpx.Response(
            200,
            json={"data": {"id": "123", "userName": "elonmusk", "name": "Elon Musk"}},
        )
    )
    result = await provider.get_accounts_by_usernames(["elonmusk"])
    assert len(result.items) == 1
    assert result.items[0].username == "elonmusk"
    assert result.errors == []


@respx.mock
async def test_get_accounts_returns_failed_as_errors(provider):
    call_count = 0

    def side_effect(request):
        nonlocal call_count
        call_count += 1
        if call_count == 1:
            return httpx.Response(
                200, json={"data": {"id": "1", "userName": "user1", "name": "U1"}}
            )
        return httpx.Response(500)

    respx.get(f"{BASE}/twitter/user/info").mock(side_effect=side_effect)
    # Two usernames, second fails → first returned normally, second as ErrorDTO
    result = await provider.get_accounts_by_usernames(["user1", "user2"])
    assert len(result.items) == 1
    assert result.items[0].username == "user1"
    assert len(result.errors) == 1
    assert result.errors[0].source == "user2"
    assert result.errors[0].status_code == 500


@respx.mock
async def test_get_accounts_partial_not_found(provider):
    call_count = 0

    def side_effect(request):
        nonlocal call_count
        call_count += 1
        if call_count == 1:
            return httpx.Response(
                200, json={"data": {"id": "1", "userName": "alive", "name": "A"}}
            )
        return httpx.Response(200, json={"data": {}})

    respx.get(f"{BASE}/twitter/user/info").mock(side_effect=side_effect)
    # one account returns, another not found → partial result, no raise
    result = await provider.get_accounts_by_usernames(["alive", "ghost"])
    assert len(result.items) == 1
    assert result.items[0].username == "alive"
    assert len(result.errors) == 1
    assert result.errors[0].source == "ghost"
    assert result.errors[0].status_code == 404


@respx.mock
async def test_get_accounts_all_failed_raises(provider):
    respx.get(f"{BASE}/twitter/user/info").mock(
        return_value=httpx.Response(200, json={"data": {}})
    )
    # every username fails → ProviderError instead of empty result
    with pytest.raises(ProviderError):
        await provider.get_accounts_by_usernames(["ghost"])


# ── pagination ─────────────────────────────────────────────────────────────────


@respx.mock
async def test_single_page_returns_cursor(provider):
    respx.get(f"{BASE}/twitter/user/search").mock(
        return_value=httpx.Response(
            200,
            json={
                "users": [{"id": "1", "userName": "test", "name": "Test"}],
                "has_next_page": True,
                "next_cursor": "cursor_abc",
            },
        )
    )
    result = await provider.search_accounts("test", Page(max_pages=1))
    assert len(result.items) == 1
    assert result.has_next_page is True
    assert result.next_cursor == "cursor_abc"


@respx.mock
async def test_multi_page_collects_all_items(provider):
    page = 0

    def side_effect(request):
        nonlocal page
        page += 1
        if page == 1:
            return httpx.Response(
                200,
                json={
                    "users": [{"id": "1", "userName": "u1", "name": "U1"}],
                    "has_next_page": True,
                    "next_cursor": "cur2",
                },
            )
        return httpx.Response(
            200,
            json={
                "users": [{"id": "2", "userName": "u2", "name": "U2"}],
                "has_next_page": False,
                "next_cursor": "",
            },
        )

    respx.get(f"{BASE}/twitter/user/search").mock(side_effect=side_effect)
    result = await provider.search_accounts("test", Page(max_pages=2))
    assert len(result.items) == 2
    assert result.has_next_page is False
    assert page == 2


@respx.mock
async def test_search_accounts_applies_limit(provider):
    respx.get(f"{BASE}/twitter/user/search").mock(
        return_value=httpx.Response(
            200,
            json={
                "users": [
                    {"id": "1", "userName": "u1", "name": "U1"},
                    {"id": "2", "userName": "u2", "name": "U2"},
                ],
                "has_next_page": True,
                "next_cursor": "cur2",
            },
        )
    )
    result = await provider.search_accounts("test", Page(max_pages=3, limit=1))
    assert len(result.items) == 1
    assert result.items[0].username == "u1"
    assert result.has_next_page is True
    assert result.next_cursor == "cur2"


# ── retry on 429 ──────────────────────────────────────────────────────────────


@respx.mock
async def test_retries_on_rate_limit(provider):
    attempt = 0

    def side_effect(request):
        nonlocal attempt
        attempt += 1
        if attempt < 3:
            return httpx.Response(429, headers={"Retry-After": "0"})
        return httpx.Response(
            200,
            json={
                "tweets": [
                    {"id": "1", "text": "hi", "author": {"id": "a", "userName": "u"}}
                ]
            },
        )

    respx.get(f"{BASE}/twitter/tweets").mock(side_effect=side_effect)
    tweets = await provider.get_tweets_by_ids(["1"])
    assert len(tweets) == 1
    assert attempt == 3


# ── get_tweet_replies returns tweets ──────────────────────────────────────────


@respx.mock
async def test_get_tweet_replies(provider):
    respx.get(f"{BASE}/twitter/tweet/replies").mock(
        return_value=httpx.Response(
            200,
            json={
                "tweets": [
                    {
                        "id": "r1",
                        "text": "reply!",
                        "author": {"id": "x", "userName": "rx"},
                    }
                ],
                "has_next_page": False,
                "next_cursor": "",
            },
        )
    )
    result = await provider.get_tweet_replies("123")
    assert len(result.items) == 1
    assert result.items[0].id == "r1"


@respx.mock
async def test_search_tweets_builds_query_filters(provider):
    route = respx.get(f"{BASE}/twitter/tweet/advanced_search").mock(
        return_value=httpx.Response(
            200,
            json={
                "tweets": [
                    {"id": "1", "text": "hello", "author": {"id": "a", "userName": "u"}}
                ],
                "has_next_page": False,
                "next_cursor": "",
            },
        )
    )
    result = await provider.search_tweets(
        "AI",
        filters=TweetSearchFilters(
            since_date="2025-01-01",
            until_date="2025-01-10",
            include_replies=False,
        ),
    )
    assert len(result.items) == 1
    assert route.calls
    params = route.calls[0].request.url.params
    assert params["query"] == "AI since:2025-01-01 until:2025-01-10 -filter:replies"


# ── get_account_posts unwraps nested data.tweets ──────────────────────────────


@respx.mock
async def test_get_account_posts_nested(provider):
    respx.get(f"{BASE}/twitter/user/last_tweets").mock(
        return_value=httpx.Response(
            200,
            json={
                "data": {
                    "tweets": [
                        {
                            "id": "t1",
                            "text": "hi",
                            "author": {"id": "a", "userName": "u"},
                        }
                    ]
                },
                "has_next_page": False,
                "next_cursor": "",
            },
        )
    )
    result = await provider.get_account_posts("elonmusk")
    assert len(result.items) == 1
    assert result.items[0].id == "t1"


# ── aclose ────────────────────────────────────────────────────────────────────


async def test_aclose_does_not_raise(provider):
    await provider.aclose()
