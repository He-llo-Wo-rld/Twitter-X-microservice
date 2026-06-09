from fastapi import APIRouter, Depends, Query

from app.api.deps import get_account_service
from app.api.params import Limit, Pagination, SearchQuery, Username
from app.schemas.accounts import AccountListResponse, PaginatedAccountsResponse
from app.schemas.tweets import PaginatedTweetsResponse
from app.services.accounts import AccountService

router = APIRouter(prefix="/accounts", tags=["accounts"])


@router.get("/predefined", response_model=AccountListResponse)
async def get_predefined_accounts(
    service: AccountService = Depends(get_account_service),
) -> AccountListResponse:
    accounts = await service.get_predefined_accounts()
    return AccountListResponse(accounts=accounts, total=len(accounts))


@router.get("/search", response_model=PaginatedAccountsResponse)
async def search_accounts(
    query: SearchQuery,
    page: Pagination,
    limit: Limit = None,
    service: AccountService = Depends(get_account_service),
) -> PaginatedAccountsResponse:
    result = await service.search_accounts(query, page, limit=limit)
    return PaginatedAccountsResponse(
        accounts=result.items,
        has_next_page=result.has_next_page,
        next_cursor=result.next_cursor,
        total=len(result.items),
    )


@router.get("/{username}/posts", response_model=PaginatedTweetsResponse)
async def get_account_posts(
    username: Username,
    page: Pagination,
    limit: Limit = None,
    include_replies: bool = Query(default=True),
    service: AccountService = Depends(get_account_service),
) -> PaginatedTweetsResponse:
    result = await service.get_account_posts(
        username,
        include_replies=include_replies,
        page=page,
        limit=limit,
    )
    return PaginatedTweetsResponse(
        tweets=result.items,
        has_next_page=result.has_next_page,
        next_cursor=result.next_cursor,
        total=len(result.items),
    )
