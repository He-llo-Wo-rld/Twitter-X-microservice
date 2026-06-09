from app.domain.models import (
    Account,
    BulkResult,
    ErrorDTO,
    Page,
    PaginatedResult,
    Tweet,
    TweetSearchFilters,
)

# helpers


def _account(**kw) -> Account:
    return Account(**{"id": "1", "username": "testuser", "name": "Test", **kw})


def _bulk(items, errors=None) -> BulkResult:
    return BulkResult(items=items, errors=errors or [])


def _tweet(**kw) -> Tweet:
    return Tweet(
        **{"id": "1", "text": "hi", "author_username": "u", "author_id": "1", **kw}
    )


def _paginated(items, *, has_next=False, next_cursor="") -> PaginatedResult:
    return PaginatedResult(items=items, has_next_page=has_next, next_cursor=next_cursor)


# ── /health ────────────────────────────────────────────────────────────────────


def test_health(client):
    c, _ = client
    r = c.get("/health")
    assert r.status_code == 200
    assert r.json()["status"] == "ok"


# ── /accounts/predefined ──────────────────────────────────────────────────────


def test_get_predefined_accounts(client):
    c, mock = client
    mock.get_accounts_by_usernames.return_value = _bulk([_account(username="elonmusk")])
    r = c.get("/accounts/predefined")
    assert r.status_code == 200
    data = r.json()
    assert data["total"] == 1
    assert data["accounts"][0]["username"] == "elonmusk"
    assert "duration_ms" in data["meta"]


def test_get_accounts_by_usernames(client):
    c, mock = client
    mock.get_accounts_by_usernames.return_value = _bulk([_account(username="elonmusk")])
    r = c.get("/accounts?usernames=elonmusk")
    assert r.status_code == 200
    data = r.json()
    assert data["total"] == 1
    assert data["accounts"][0]["username"] == "elonmusk"
    assert "duration_ms" in data["meta"]


def test_get_accounts_partial_with_errors(client):
    c, mock = client
    mock.get_accounts_by_usernames.return_value = _bulk(
        [_account(username="elonmusk")],
        [ErrorDTO(source="ghost", error="Account not found", status_code=404)],
    )
    r = c.get("/accounts?usernames=elonmusk,ghost")
    assert r.status_code == 200
    data = r.json()
    assert data["total"] == 1
    assert len(data["errors"]) == 1
    assert data["errors"][0]["source"] == "ghost"
    assert data["errors"][0]["status_code"] == 404


# ── /accounts/search ──────────────────────────────────────────────────────────


def test_search_accounts(client):
    c, mock = client
    mock.search_accounts.return_value = _paginated([_account()])
    r = c.get("/accounts/search?query=test")
    assert r.status_code == 200
    assert r.json()["total"] == 1
    assert "duration_ms" in r.json()["meta"]


def test_search_accounts_requires_query(client):
    c, _ = client
    r = c.get("/accounts/search")
    assert r.status_code == 422


def test_search_accounts_passes_cursor(client):
    c, mock = client
    mock.search_accounts.return_value = _paginated(
        [_account()], has_next=True, next_cursor="abc"
    )
    r = c.get("/accounts/search?query=x&cursor=prev_cursor&max_pages=2")
    assert r.status_code == 200
    mock.search_accounts.assert_called_once_with(
        "x", page=Page(cursor="prev_cursor", max_pages=2, limit=None)
    )
    assert r.json()["next_cursor"] == "abc"


# ── /accounts/{username}/posts ────────────────────────────────────────────────


def test_get_account_posts(client):
    c, mock = client
    mock.get_account_posts.return_value = _paginated(
        [_tweet()], has_next=True, next_cursor="next"
    )
    r = c.get("/accounts/elonmusk/posts")
    assert r.status_code == 200
    data = r.json()
    assert data["total"] == 1
    assert data["has_next_page"] is True
    assert data["next_cursor"] == "next"
    assert "duration_ms" in data["meta"]


# ── /tweets/by-ids ────────────────────────────────────────────────────────────


def test_get_tweets_by_ids(client):
    c, mock = client
    mock.get_tweets_by_ids.return_value = [_tweet(id="123"), _tweet(id="456")]
    r = c.get("/tweets/by-ids?ids=123,456")
    assert r.status_code == 200
    data = r.json()
    assert data["total"] == 2
    assert "duration_ms" in data["meta"]


def test_get_tweets_by_ids_requires_ids(client):
    c, _ = client
    r = c.get("/tweets/by-ids")
    assert r.status_code == 422


def test_get_tweets_by_ids_blank_ids(client):
    c, _ = client
    r = c.get("/tweets/by-ids?ids=%20%2C%20")
    assert r.status_code == 422


def test_get_tweets_by_ids_too_many(client):
    c, _ = client
    ids = ",".join(str(i) for i in range(101))
    r = c.get(f"/tweets/by-ids?ids={ids}")
    assert r.status_code == 422


# ── /tweets/search ────────────────────────────────────────────────────────────


def test_search_tweets(client):
    c, mock = client
    mock.search_tweets.return_value = _paginated([_tweet()])
    r = c.get("/tweets/search?query=AI")
    assert r.status_code == 200
    assert r.json()["total"] == 1
    assert "duration_ms" in r.json()["meta"]


def test_search_tweets_with_filters(client):
    c, mock = client
    mock.search_tweets.return_value = _paginated([_tweet()])
    r = c.get(
        "/tweets/search?query=AI&since_date=2025-01-01&until_date=2025-01-10"
        "&include_replies=false&limit=5"
    )
    assert r.status_code == 200
    mock.search_tweets.assert_called_once_with(
        "AI",
        query_type="Latest",
        page=Page(cursor="", max_pages=1, limit=5),
        filters=TweetSearchFilters(
            since_date="2025-01-01",
            until_date="2025-01-10",
            include_replies=False,
        ),
    )


def test_search_tweets_invalid_date_range(client):
    c, _ = client
    r = c.get("/tweets/search?query=AI&since_date=2025-01-10&until_date=2025-01-01")
    assert r.status_code == 422


def test_search_tweets_invalid_query_type(client):
    c, _ = client
    r = c.get("/tweets/search?query=AI&query_type=Invalid")
    assert r.status_code == 422


def test_search_tweets_blank_query(client):
    c, _ = client
    r = c.get("/tweets/search?query=")
    assert r.status_code == 422


def test_tweet_replies_non_numeric_id(client):
    c, _ = client
    r = c.get("/tweets/abc/replies")
    assert r.status_code == 422


# ── /tweets/{tweet_id}/replies ────────────────────────────────────────────────


def test_get_tweet_replies(client):
    c, mock = client
    mock.get_tweet_replies.return_value = _paginated([_tweet(), _tweet(id="2")])
    r = c.get("/tweets/123/replies")
    assert r.status_code == 200
    assert r.json()["total"] == 2
    assert "duration_ms" in r.json()["meta"]


def test_search_accounts_limit(client):
    c, mock = client
    mock.search_accounts.return_value = _paginated([_account()])
    r = c.get("/accounts/search?query=test&limit=5")
    assert r.status_code == 200
    mock.search_accounts.assert_called_once_with(
        "test", page=Page(cursor="", max_pages=1, limit=5)
    )


def test_account_posts_limit(client):
    c, mock = client
    mock.get_account_posts.return_value = _paginated([_tweet()])
    r = c.get("/accounts/elonmusk/posts?limit=5")
    assert r.status_code == 200
    mock.get_account_posts.assert_called_once_with(
        "elonmusk",
        include_replies=True,
        page=Page(cursor="", max_pages=1, limit=5),
    )
