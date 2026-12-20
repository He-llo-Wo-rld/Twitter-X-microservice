# Twitter/X Microservice

A FastAPI microservice for collecting account and post data from Twitter/X through the
TwitterAPI.io-compatible read API.

**Architecture: Ports & Adapters.** The business logic in `services/` talks to the outside
world exclusively through the `SocialDataProvider` abstraction (the _port_). To plug in a new
data source you only implement that interface (an _adapter_) and register it in `factory.py` —
no service code changes required.

---

## Requirements

- Python 3.14+
- An API key for a compatible HTTPS service. TwitterAPI.io has shut down (HTTP 410).
- Optional: Docker + Docker Compose

---

## Quick start

```bash
# 1. Configure a trusted compatible origin and a key issued by that service
cp .env.example .env
# then edit .env and set:
#   TWITTER_COMPAT_ORIGIN=https://read.example
#   TWITTER_COMPAT_KEY=<matching key>

# 2. Install dependencies (using uv)
pip install uv
uv pip install -e ".[dev]"

# 3. Run the server
uvicorn app.main:app --reload
```

Or run everything in Docker:

```bash
docker compose up --build
```

Once running:

- Swagger UI: http://localhost:8000/docs
- Health check: http://localhost:8000/health

> **Note on the free tier:** TwitterAPI.io's free plan is limited to ~1 request every 5 seconds.
> When the limit is hit the upstream returns `429` with a `Retry-After` header; the service
> retries automatically (see `app/core/http.py`), so requests may occasionally take a few seconds.

---

## API endpoints

### 1. Predefined accounts

Returns the accounts configured via `PREDEFINED_USERNAMES`.

```bash
curl http://localhost:8000/accounts/predefined
```

### 2. Search accounts by keyword

```bash
curl "http://localhost:8000/accounts/search?query=elon"

# with pagination (pass the cursor from the previous response)
curl "http://localhost:8000/accounts/search?query=elon&cursor=NEXT_CURSOR"

# collect up to 3 pages in a single call
curl "http://localhost:8000/accounts/search?query=elon&max_pages=3"
```

### 3. Account posts (with optional replies)

```bash
curl "http://localhost:8000/accounts/elonmusk/posts"

# exclude replies
curl "http://localhost:8000/accounts/elonmusk/posts?include_replies=false"

# next page
curl "http://localhost:8000/accounts/elonmusk/posts?cursor=NEXT_CURSOR"
```

### 4. Posts by ID list

```bash
curl "http://localhost:8000/tweets/by-ids?ids=1846987139428634858,1866332309399781537"
```

### 5. Search posts by query

```bash
curl "http://localhost:8000/tweets/search?query=AI+agents"

# Top tweets instead of the default Latest
curl "http://localhost:8000/tweets/search?query=AI+agents&query_type=Top"
```

### 6. Replies to a post

```bash
curl "http://localhost:8000/tweets/1846987139428634858/replies"

# next page
curl "http://localhost:8000/tweets/1846987139428634858/replies?cursor=NEXT_CURSOR"
```

### Common query parameters

| Parameter         | Applies to               | Description                                          |
| ----------------- | ------------------------ | ---------------------------------------------------- |
| `cursor`          | search / posts / replies | Pagination cursor returned by the previous response. |
| `max_pages`       | search / posts / replies | Fetch up to N pages in one call (1–10, default `1`). |
| `include_replies` | account posts            | Include replies in the result (default `true`).      |
| `query_type`      | tweet search             | `Latest` (default) or `Top`.                         |

---

## Configuration

The example origin is optional. Keep `PROVIDER=twitterapi_io` for this wire format.
Set both compatibility variables or neither. Removing both restores the original
host and key selection. Start fresh without a cursor from another host.
Calls may be billed per result before local limits are applied. Use one page
when checking an integration. On Blipbird, use `include_replies=false` for
original posts. The true value selects replies instead of a combined timeline.

All settings are read from environment variables (see `.env.example`):

| Variable               | Default                    | Description                                |
| ---------------------- | -------------------------- | ------------------------------------------ |
| `TWITTER_COMPAT_ORIGIN` | — | Optional HTTPS origin without a path. |
| `TWITTER_COMPAT_KEY` | — | Required with the compatible origin. |
| `TWITTER_API_KEY` | — | Legacy key for the retired default host only. |
| `PROVIDER`             | `twitterapi_io`            | Active data provider.                      |
| `PREDEFINED_USERNAMES` | `elonmusk,realDonaldTrump` | Accounts served by `/accounts/predefined`. |
| `LOG_LEVEL`            | `INFO`                     | Logging level.                             |
| `DEBUG`                | `false`                    | Debug mode.                                |
| `HTTP_TIMEOUT`         | `30.0`                     | Upstream request timeout (seconds).        |
| `HTTP_MAX_RETRIES`     | `3`                        | Retry attempts on rate limit / 5xx.        |

---

## Tests

```bash
pytest                       # all tests
pytest tests/unit/           # pure unit tests for mappers
pytest tests/test_provider/  # provider tests with mocked HTTP (respx)
pytest tests/e2e/            # endpoint tests with a mocked provider
```

---

## Project structure

```
app/
  main.py                    # FastAPI app, lifespan, exception handler wiring
  core/
    config.py                # pydantic-settings (env-based configuration)
    exceptions.py            # AppError -> ProviderError -> RateLimit/Upstream/...
    http.py                  # HttpClient with tenacity retries + rate-limit handling
    log.py                   # structlog JSON logging
    middleware.py            # request ID + request/response logging
  domain/
    models.py                # Account, Tweet, Page, PaginatedResult[T]
    ports.py                 # SocialDataProvider ABC (the single extension point)
  providers/
    factory.py               # selects the provider based on the PROVIDER env var
    twitterapi_io/
      client.py              # low-level HTTP calls to TwitterAPI.io
      mappers.py             # TwitterAPI.io JSON -> domain models
      provider.py            # SocialDataProvider implementation + pagination
  services/
    accounts.py              # account business logic (through the port only)
    tweets.py                # post business logic (through the port only)
  api/
    deps.py                  # FastAPI DI: get_provider -> get_*_service
    params.py                # shared, reusable query/path parameter definitions
    routers/
      accounts.py            # endpoints 1, 2, 3
      tweets.py              # endpoints 4, 5, 6
  schemas/
    accounts.py              # account response DTOs
    tweets.py                # post response DTOs
tests/
  unit/test_mappers.py                  # pure unit tests for the mappers
  test_provider/test_twitterapi_io.py   # respx mock + retries + pagination
  e2e/test_endpoints.py                 # all 6 endpoints via TestClient + AsyncMock
```

---

## Adding a new provider

```python
# 1. Create app/providers/my_provider/provider.py
class MyProvider(SocialDataProvider):
    async def get_accounts_by_usernames(self, usernames): ...
    # ... implement the remaining SocialDataProvider methods

# 2. Register it in app/providers/factory.py
if provider_name == "my_provider":
    from app.providers.my_provider.provider import MyProvider
    return MyProvider(api_key=api_key)

# 3. Point the environment at it: PROVIDER=my_provider
```

No code in `services/` needs to change.
