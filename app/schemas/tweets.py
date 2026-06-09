from pydantic import BaseModel

from app.domain.models import Tweet


class TweetListResponse(BaseModel):
    tweets: list[Tweet]
    total: int


class PaginatedTweetsResponse(BaseModel):
    tweets: list[Tweet]
    has_next_page: bool
    next_cursor: str
    total: int
