from pydantic import BaseModel

from app.domain.models import Account
from app.schemas.common import ResponseMeta


class AccountListResponse(BaseModel):
    accounts: list[Account]
    total: int
    meta: ResponseMeta


class PaginatedAccountsResponse(BaseModel):
    accounts: list[Account]
    has_next_page: bool
    next_cursor: str
    total: int
    meta: ResponseMeta
