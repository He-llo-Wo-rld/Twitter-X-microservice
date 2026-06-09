from datetime import date
from typing import Annotated

from fastapi import Depends, Path, Query

from app.core.exceptions import InputValidationError
from app.domain.models import Page, TweetSearchFilters


def _pagination(
    cursor: str = Query(default="", max_length=500),
    max_pages: int = Query(default=1, ge=1, le=10),
    limit: int | None = Query(default=None, ge=1, le=100),
) -> Page:
    return Page(cursor=cursor, max_pages=max_pages, limit=limit)


def _usernames(
    usernames: str = Query(..., min_length=1, max_length=1000),
) -> list[str]:
    parsed = [username.strip() for username in usernames.split(",") if username.strip()]
    if not parsed:
        raise InputValidationError("No valid usernames provided")
    if len(parsed) > 100:
        raise InputValidationError("Too many usernames (max 100)")
    return parsed


def _tweet_search_filters(
    since_date: date | None = Query(default=None),
    until_date: date | None = Query(default=None),
    include_replies: bool = Query(default=True),
) -> TweetSearchFilters:
    if since_date and until_date and since_date > until_date:
        raise InputValidationError(
            "since_date must be less than or equal to until_date"
        )
    return TweetSearchFilters(
        since_date=since_date.isoformat() if since_date else None,
        until_date=until_date.isoformat() if until_date else None,
        include_replies=include_replies,
    )


Pagination = Annotated[Page, Depends(_pagination)]
SearchQuery = Annotated[str, Query(min_length=1, max_length=200)]
Usernames = Annotated[list[str], Depends(_usernames)]
TweetFilters = Annotated[TweetSearchFilters, Depends(_tweet_search_filters)]
Username = Annotated[str, Path(min_length=1, max_length=15, pattern=r"^[A-Za-z0-9_]+$")]
TweetId = Annotated[str, Path(min_length=1, max_length=30, pattern=r"^[0-9]+$")]
