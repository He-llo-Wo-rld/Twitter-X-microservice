from abc import ABC, abstractmethod

from app.domain.models import Account, Page, PaginatedResult, Tweet


class SocialDataProvider(ABC):
    @abstractmethod
    async def get_accounts_by_usernames(
        self, usernames: list[str]
    ) -> list[Account]: ...

    @abstractmethod
    async def search_accounts(
        self,
        query: str,
        page: Page = Page(),
        limit: int | None = None,
    ) -> PaginatedResult[Account]: ...

    @abstractmethod
    async def get_account_posts(
        self,
        username: str,
        include_replies: bool = True,
        page: Page = Page(),
        limit: int | None = None,
    ) -> PaginatedResult[Tweet]: ...

    @abstractmethod
    async def get_tweets_by_ids(self, tweet_ids: list[str]) -> list[Tweet]: ...

    @abstractmethod
    async def search_tweets(
        self,
        query: str,
        query_type: str = "Latest",
        page: Page = Page(),
        limit: int | None = None,
        since_date: str | None = None,
        until_date: str | None = None,
        include_replies: bool = True,
    ) -> PaginatedResult[Tweet]: ...

    @abstractmethod
    async def get_tweet_replies(
        self, tweet_id: str, page: Page = Page(), limit: int | None = None
    ) -> PaginatedResult[Tweet]: ...
