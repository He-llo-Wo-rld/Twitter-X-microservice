from fastapi import Depends, Request

from app.domain.ports import SocialDataProvider
from app.services.accounts import AccountService
from app.services.tweets import TweetService


def get_provider(request: Request) -> SocialDataProvider:
    return request.app.state.provider  # type: ignore[no-any-return]


def get_account_service(
    provider: SocialDataProvider = Depends(get_provider),
) -> AccountService:
    return AccountService(provider)


def get_tweet_service(
    provider: SocialDataProvider = Depends(get_provider),
) -> TweetService:
    return TweetService(provider)
