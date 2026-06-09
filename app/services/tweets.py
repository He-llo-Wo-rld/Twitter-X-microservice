from app.domain.models import Page, PaginatedResult, Tweet, TweetSearchFilters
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
        filters: TweetSearchFilters = TweetSearchFilters(),
    ) -> PaginatedResult[Tweet]:
        return await self._provider.search_tweets(
            query,
            query_type=query_type,
            page=page,
            filters=filters,
        )

    async def get_replies(
        self,
        tweet_id: str,
        page: Page = Page(),
    ) -> PaginatedResult[Tweet]:
        return await self._provider.get_tweet_replies(tweet_id, page=page)
