from app.domain.models import Page, PaginatedResult, Tweet
from app.domain.ports import SocialDataProvider


class TweetService:

    def __init__(self, provider: SocialDataProvider) -> None:
        self._provider = provider

    async def get_by_ids(self, tweet_ids: list[str]) -> list[Tweet]:
        return await self._provider.get_tweets_by_ids(tweet_ids)

    async def search(
        self,
        query: str,
        query_type: str = "Latest",
        page: Page = Page(),
        limit: int | None = None,
        since_date: str | None = None,
        until_date: str | None = None,
        include_replies: bool = True,
    ) -> PaginatedResult[Tweet]:
        return await self._provider.search_tweets(
            query,
            query_type=query_type,
            page=page,
            limit=limit,
            since_date=since_date,
            until_date=until_date,
            include_replies=include_replies,
        )

    async def get_replies(
        self,
        tweet_id: str,
        page: Page = Page(),
        limit: int | None = None,
    ) -> PaginatedResult[Tweet]:
        if limit is None:
            return await self._provider.get_tweet_replies(tweet_id, page=page)
        return await self._provider.get_tweet_replies(
            tweet_id, page=page, limit=limit
        )
