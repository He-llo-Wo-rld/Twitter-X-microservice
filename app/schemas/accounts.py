from pydantic import BaseModel

from app.domain.models import Account


class AccountListResponse(BaseModel):
    accounts: list[Account]
    total: int


class PaginatedAccountsResponse(BaseModel):
    accounts: list[Account]
    has_next_page: bool
    next_cursor: str
    total: int
