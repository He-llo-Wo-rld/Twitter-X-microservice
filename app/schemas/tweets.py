from pydantic import BaseModel

from app.domain.models import Tweet
from app.schemas.common import ResponseMeta


class TweetListResponse(BaseModel):
    tweets: list[Tweet]
    total: int
    meta: ResponseMeta


class PaginatedTweetsResponse(BaseModel):
    tweets: list[Tweet]
    has_next_page: bool
    next_cursor: str
    total: int
    meta: ResponseMeta
