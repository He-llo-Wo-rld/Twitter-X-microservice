from time import perf_counter

from fastapi import APIRouter, Depends, Query

from app.api.deps import get_account_service
from app.api.params import Pagination, SearchQuery, Username, Usernames
from app.schemas.accounts import AccountListResponse, PaginatedAccountsResponse
from app.schemas.common import ResponseMeta
from app.schemas.tweets import PaginatedTweetsResponse
from app.services.accounts import AccountService

router = APIRouter(prefix="/accounts", tags=["accounts"])


@router.get("/predefined", response_model=AccountListResponse)
async def get_predefined_accounts(
    service: AccountService = Depends(get_account_service),
) -> AccountListResponse:
    started_at = perf_counter()
    result = await service.get_predefined_accounts()
    return AccountListResponse(
        accounts=result.items,
        total=len(result.items),
        errors=result.errors,
        meta=ResponseMeta(duration_ms=int((perf_counter() - started_at) * 1000)),
    )


@router.get("", response_model=AccountListResponse)
async def get_accounts_by_usernames(
    usernames: Usernames,
    service: AccountService = Depends(get_account_service),
) -> AccountListResponse:
    started_at = perf_counter()
    result = await service.get_accounts_by_usernames(usernames)
    return AccountListResponse(
        accounts=result.items,
        total=len(result.items),
        errors=result.errors,
        meta=ResponseMeta(duration_ms=int((perf_counter() - started_at) * 1000)),
    )


@router.get("/search", response_model=PaginatedAccountsResponse)
async def search_accounts(
    query: SearchQuery,
    page: Pagination,
    service: AccountService = Depends(get_account_service),
) -> PaginatedAccountsResponse:
    started_at = perf_counter()
    result = await service.search_accounts(query, page)
    return PaginatedAccountsResponse(
        accounts=result.items,
        has_next_page=result.has_next_page,
        next_cursor=result.next_cursor,
        total=len(result.items),
        meta=ResponseMeta(duration_ms=int((perf_counter() - started_at) * 1000)),
    )


@router.get("/{username}/posts", response_model=PaginatedTweetsResponse)
async def get_account_posts(
    username: Username,
    page: Pagination,
    include_replies: bool = Query(default=True),
    service: AccountService = Depends(get_account_service),
) -> PaginatedTweetsResponse:
    started_at = perf_counter()
    result = await service.get_account_posts(
        username,
        include_replies=include_replies,
        page=page,
    )
    return PaginatedTweetsResponse(
        tweets=result.items,
        has_next_page=result.has_next_page,
        next_cursor=result.next_cursor,
        total=len(result.items),
        meta=ResponseMeta(duration_ms=int((perf_counter() - started_at) * 1000)),
    )
