import os

# Must be set BEFORE any app module is imported (Settings() is created at module level)
os.environ.setdefault("TWITTER_API_KEY", "test_key_for_tests")
# Disable real rate limiting in tests so the suite stays fast.
os.environ.setdefault("RATE_LIMIT_MAX_RATE", "100000")
os.environ.setdefault("RATE_LIMIT_TIME_PERIOD", "1")

from unittest.mock import AsyncMock  # noqa: E402

import pytest  # noqa: E402
from fastapi.testclient import TestClient  # noqa: E402

from app.api.deps import get_provider  # noqa: E402
from app.domain.models import Account, Tweet  # noqa: E402
from app.domain.ports import SocialDataProvider  # noqa: E402
from app.main import app  # noqa: E402


@pytest.fixture
def mock_provider() -> AsyncMock:
    return AsyncMock(spec=SocialDataProvider)


@pytest.fixture
def client(mock_provider: AsyncMock):
    app.dependency_overrides[get_provider] = lambda: mock_provider
    with TestClient(app) as c:
        yield c, mock_provider
    app.dependency_overrides.clear()


@pytest.fixture
def sample_account() -> Account:
    return Account(
        id="44196397",
        username="elonmusk",
        name="Elon Musk",
        description="CEO of Tesla & SpaceX",
        followers=200_000_000,
        following=500,
        tweet_count=50_000,
        is_verified=True,
    )


@pytest.fixture
def sample_tweet() -> Tweet:
    return Tweet(
        id="1846987139428634858",
        text="Hello world!",
        author_username="elonmusk",
        author_id="44196397",
        created_at="2024-10-17T20:00:00.000Z",
        like_count=50_000,
    )
