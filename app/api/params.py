from datetime import date
from typing import Annotated

from fastapi import Depends, Path, Query

from app.domain.models import Page


def _pagination(
    cursor: str = Query(default="", max_length=500),
    max_pages: int = Query(default=1, ge=1, le=10),
) -> Page:
    return Page(cursor=cursor, max_pages=max_pages)


Pagination = Annotated[Page, Depends(_pagination)]
SearchQuery = Annotated[str, Query(min_length=1, max_length=200)]
Limit = Annotated[int | None, Query(ge=1, le=100)]
SinceDate = Annotated[date | None, Query()]
UntilDate = Annotated[date | None, Query()]
Username = Annotated[str, Path(min_length=1, max_length=15, pattern=r"^[A-Za-z0-9_]+$")]
TweetId = Annotated[str, Path(min_length=1, max_length=30, pattern=r"^[0-9]+$")]
