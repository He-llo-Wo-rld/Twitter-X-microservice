from app.core.config import settings
from app.domain.models import Account, Page, PaginatedResult, Tweet
from app.domain.ports import SocialDataProvider


class AccountService:

    def __init__(self, provider: SocialDataProvider) -> None:
        self._provider = provider

    async def get_predefined_accounts(self) -> list[Account]:
        return await self._provider.get_accounts_by_usernames(
            settings.get_predefined_usernames()
        )

    async def search_accounts(
        self,
        query: str,
        page: Page = Page(),
        limit: int | None = None,
    ) -> PaginatedResult[Account]:
        if limit is None:
            return await self._provider.search_accounts(query, page=page)
        return await self._provider.search_accounts(query, page=page, limit=limit)

    async def get_account_posts(
        self,
        username: str,
        include_replies: bool = True,
        page: Page = Page(),
        limit: int | None = None,
    ) -> PaginatedResult[Tweet]:
        if limit is None:
            return await self._provider.get_account_posts(
                username, include_replies=include_replies, page=page
            )
        return await self._provider.get_account_posts(
            username,
            include_replies=include_replies,
            page=page,
            limit=limit,
        )
