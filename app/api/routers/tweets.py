from typing import Annotated, Literal

from fastapi import APIRouter, Depends, HTTPException, Query

from app.api.deps import get_tweet_service
from app.api.params import Limit, Pagination, SearchQuery, SinceDate, TweetId, UntilDate
from app.schemas.tweets import PaginatedTweetsResponse, TweetListResponse
from app.services.tweets import TweetService

router = APIRouter(prefix="/tweets", tags=["tweets"])


@router.get("/by-ids", response_model=TweetListResponse)
async def get_tweets_by_ids(
    ids: str = Query(..., min_length=1, max_length=1000),
    service: TweetService = Depends(get_tweet_service),
) -> TweetListResponse:
    tweet_ids = [tid.strip() for tid in ids.split(",") if tid.strip()]
    if not tweet_ids:
        raise HTTPException(status_code=422, detail="No valid tweet ids provided")
    if len(tweet_ids) > 100:
        raise HTTPException(status_code=422, detail="Too many tweet ids (max 100)")
    tweets = await service.get_by_ids(tweet_ids)
    return TweetListResponse(tweets=tweets, total=len(tweets))


@router.get("/search", response_model=PaginatedTweetsResponse)
async def search_tweets(
    query: SearchQuery,
    page: Pagination,
    limit: Limit = None,
    since_date: SinceDate = None,
    until_date: UntilDate = None,
    include_replies: bool = Query(default=True),
    query_type: Annotated[Literal["Latest", "Top"], Query()] = "Latest",
    service: TweetService = Depends(get_tweet_service),
) -> PaginatedTweetsResponse:
    if since_date and until_date and since_date > until_date:
        raise HTTPException(
            status_code=422,
            detail="since_date must be less than or equal to until_date",
        )
    result = await service.search(
        query,
        query_type=query_type,
        page=page,
        limit=limit,
        since_date=since_date.isoformat() if since_date else None,
        until_date=until_date.isoformat() if until_date else None,
        include_replies=include_replies,
    )
    return PaginatedTweetsResponse(
        tweets=result.items,
        has_next_page=result.has_next_page,
        next_cursor=result.next_cursor,
        total=len(result.items),
    )


@router.get("/{tweet_id}/replies", response_model=PaginatedTweetsResponse)
async def get_tweet_replies(
    tweet_id: TweetId,
    page: Pagination,
    limit: Limit = None,
    service: TweetService = Depends(get_tweet_service),
) -> PaginatedTweetsResponse:
    result = await service.get_replies(tweet_id, page=page, limit=limit)
    return PaginatedTweetsResponse(
        tweets=result.items,
        has_next_page=result.has_next_page,
        next_cursor=result.next_cursor,
        total=len(result.items),
    )
