from time import perf_counter
from typing import Annotated, Literal

from fastapi import APIRouter, Depends, Query

from app.api.deps import get_tweet_service
from app.api.params import Pagination, SearchQuery, TweetFilters, TweetId
from app.core.exceptions import InputValidationError
from app.schemas.common import ResponseMeta
from app.schemas.tweets import PaginatedTweetsResponse, TweetListResponse
from app.services.tweets import TweetService

router = APIRouter(prefix="/tweets", tags=["tweets"])


@router.get("/by-ids", response_model=TweetListResponse)
async def get_tweets_by_ids(
    ids: str = Query(..., min_length=1, max_length=1000),
    service: TweetService = Depends(get_tweet_service),
) -> TweetListResponse:
    started_at = perf_counter()
    tweet_ids = [tid.strip() for tid in ids.split(",") if tid.strip()]
    if not tweet_ids:
        raise InputValidationError("No valid tweet ids provided")
    if len(tweet_ids) > 100:
        raise InputValidationError("Too many tweet ids (max 100)")
    tweets = await service.get_by_ids(tweet_ids)
    return TweetListResponse(
        tweets=tweets,
        total=len(tweets),
        meta=ResponseMeta(duration_ms=int((perf_counter() - started_at) * 1000)),
    )


@router.get("/search", response_model=PaginatedTweetsResponse)
async def search_tweets(
    query: SearchQuery,
    page: Pagination,
    filters: TweetFilters,
    query_type: Annotated[Literal["Latest", "Top"], Query()] = "Latest",
    service: TweetService = Depends(get_tweet_service),
) -> PaginatedTweetsResponse:
    started_at = perf_counter()
    result = await service.search(
        query,
        query_type=query_type,
        page=page,
        filters=filters,
    )
    return PaginatedTweetsResponse(
        tweets=result.items,
        has_next_page=result.has_next_page,
        next_cursor=result.next_cursor,
        total=len(result.items),
        meta=ResponseMeta(duration_ms=int((perf_counter() - started_at) * 1000)),
    )


@router.get("/{tweet_id}/replies", response_model=PaginatedTweetsResponse)
async def get_tweet_replies(
    tweet_id: TweetId,
    page: Pagination,
    service: TweetService = Depends(get_tweet_service),
) -> PaginatedTweetsResponse:
    started_at = perf_counter()
    result = await service.get_replies(tweet_id, page=page)
    return PaginatedTweetsResponse(
        tweets=result.items,
        has_next_page=result.has_next_page,
        next_cursor=result.next_cursor,
        total=len(result.items),
        meta=ResponseMeta(duration_ms=int((perf_counter() - started_at) * 1000)),
    )
