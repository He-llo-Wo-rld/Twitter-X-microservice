from dataclasses import dataclass
from typing import Generic, TypeVar

from pydantic import BaseModel

T = TypeVar("T")


@dataclass(frozen=True)
class Page:
    cursor: str = ""
    max_pages: int = 1
    limit: int | None = None


@dataclass(frozen=True)
class TweetSearchFilters:
    since_date: str | None = None
    until_date: str | None = None
    include_replies: bool = True


class Account(BaseModel):
    id: str
    username: str
    name: str
    description: str | None = None
    followers: int | None = None
    following: int | None = None
    tweet_count: int | None = None
    is_verified: bool = False
    profile_picture: str | None = None
    created_at: str | None = None


class Tweet(BaseModel):
    id: str
    text: str
    author_username: str
    author_id: str
    created_at: str | None = None
    retweet_count: int | None = None
    reply_count: int | None = None
    like_count: int | None = None
    quote_count: int | None = None
    view_count: int | None = None
    is_reply: bool = False
    in_reply_to_id: str | None = None
    conversation_id: str | None = None
    lang: str | None = None


class PaginatedResult(BaseModel, Generic[T]):
    items: list[T]
    has_next_page: bool = False
    next_cursor: str = ""


class ErrorDTO(BaseModel):
    source: str
    error: str
    status_code: int


class BulkResult(BaseModel, Generic[T]):
    items: list[T]
    errors: list[ErrorDTO] = []
