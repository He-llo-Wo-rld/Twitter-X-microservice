import asyncio
from collections.abc import Awaitable, Callable
from typing import TypeVar

import structlog

from app.domain.models import Account, Page, PaginatedResult, Tweet
from app.domain.ports import SocialDataProvider
from app.providers.twitterapi_io import mappers
from app.providers.twitterapi_io.client import TwitterApiIoClient

logger = structlog.get_logger(__name__)

T = TypeVar("T")


class TwitterApiIoProvider(SocialDataProvider):
    def __init__(self, api_key: str) -> None:
        self._client = TwitterApiIoClient(api_key)

    async def _paginate(
        self,
        fetch: Callable[[str], Awaitable[dict]],
        items_key: str,
        mapper: Callable[[dict], T],
        page: Page,
        limit: int | None = None,
    ) -> PaginatedResult[T]:
        raw: list[dict] = []
        has_next = False
        cursor = page.cursor
        for _ in range(page.max_pages):
            data = await fetch(cursor)
            items = data.get(items_key) or []
            raw.extend(items)
            cursor = data.get("next_cursor") or ""
            upstream_has_next = bool(data.get("has_next_page")) and bool(cursor)

            if limit is not None and len(raw) >= limit:
                overflow = len(raw) > limit
                raw = raw[:limit]
                has_next = upstream_has_next or overflow
                break

            has_next = upstream_has_next
            if not has_next:
                break
        return PaginatedResult(
            items=[mapper(item) for item in raw],
            has_next_page=has_next,
            next_cursor=cursor if has_next else "",
        )

    @staticmethod
    def _build_search_query(
        query: str,
        since_date: str | None,
        until_date: str | None,
        include_replies: bool,
    ) -> str:
        parts = [query.strip()]
        if since_date:
            parts.append(f"since:{since_date}")
        if until_date:
            parts.append(f"until:{until_date}")
        if not include_replies:
            parts.append("-filter:replies")
        return " ".join(part for part in parts if part)

    async def get_accounts_by_usernames(self, usernames: list[str]) -> list[Account]:
        results = await asyncio.gather(
            *[self._client.get_user_info(u) for u in usernames],
            return_exceptions=True,
        )
        accounts: list[Account] = []
        for username, result in zip(usernames, results):
            if isinstance(result, Exception):
                logger.warning(
                    "fetch_user_failed", username=username, error=str(result)
                )
                continue
            user_data: dict = result.get("data") or {}
            if user_data.get("id"):
                accounts.append(mappers.map_account(user_data))
        return accounts

    async def search_accounts(
        self,
        query: str,
        page: Page = Page(),
        limit: int | None = None,
    ) -> PaginatedResult[Account]:
        return await self._paginate(
            lambda cur: self._client.search_users(query, cursor=cur),
            "users",
            mappers.map_account,
            page,
            limit=limit,
        )

    async def get_account_posts(
        self,
        username: str,
        include_replies: bool = True,
        page: Page = Page(),
        limit: int | None = None,
    ) -> PaginatedResult[Tweet]:
        return await self._paginate(
            lambda cur: self._client.get_user_last_tweets(
                username, include_replies=include_replies, cursor=cur
            ),
            "tweets",
            mappers.map_tweet,
            page,
            limit=limit,
        )

    async def get_tweets_by_ids(self, tweet_ids: list[str]) -> list[Tweet]:
        data = await self._client.get_tweets_by_ids(tweet_ids)
        return [mappers.map_tweet(t) for t in (data.get("tweets") or [])]

    async def search_tweets(
        self,
        query: str,
        query_type: str = "Latest",
        page: Page = Page(),
        limit: int | None = None,
        since_date: str | None = None,
        until_date: str | None = None,
        include_replies: bool = True,
    ) -> PaginatedResult[Tweet]:
        search_query = self._build_search_query(
            query,
            since_date=since_date,
            until_date=until_date,
            include_replies=include_replies,
        )
        return await self._paginate(
            lambda cur: self._client.advanced_search(
                search_query, query_type=query_type, cursor=cur
            ),
            "tweets",
            mappers.map_tweet,
            page,
            limit=limit,
        )

    async def get_tweet_replies(
        self,
        tweet_id: str,
        page: Page = Page(),
        limit: int | None = None,
    ) -> PaginatedResult[Tweet]:
        return await self._paginate(
            lambda cur: self._client.get_tweet_replies(tweet_id, cursor=cur),
            "tweets",
            mappers.map_tweet,
            page,
            limit=limit,
        )

    async def aclose(self) -> None:
        await self._client.aclose()
