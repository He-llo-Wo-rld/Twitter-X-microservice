from abc import ABC, abstractmethod

from app.domain.models import (
    Account,
    BulkResult,
    Page,
    PaginatedResult,
    Tweet,
    TweetSearchFilters,
)


class SocialDataProvider(ABC):
    @abstractmethod
    async def get_accounts_by_usernames(
        self, usernames: list[str]
    ) -> BulkResult[Account]: ...

    @abstractmethod
    async def search_accounts(
        self,
        query: str,
        page: Page = Page(),
    ) -> PaginatedResult[Account]: ...

    @abstractmethod
    async def get_account_posts(
        self,
        username: str,
        include_replies: bool = True,
        page: Page = Page(),
    ) -> PaginatedResult[Tweet]: ...

    @abstractmethod
    async def get_tweets_by_ids(self, tweet_ids: list[str]) -> list[Tweet]: ...

    @abstractmethod
    async def search_tweets(
        self,
        query: str,
        query_type: str = "Latest",
        page: Page = Page(),
        filters: TweetSearchFilters = TweetSearchFilters(),
    ) -> PaginatedResult[Tweet]: ...

    @abstractmethod
    async def get_tweet_replies(
        self, tweet_id: str, page: Page = Page()
    ) -> PaginatedResult[Tweet]: ...
