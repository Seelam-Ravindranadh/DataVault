from typing import Any
from pydantic import BaseModel


class FraudReviewUpdate(BaseModel):
    review_status: str
    reviewer_notes: str | None = None


class PaginatedResponse(BaseModel):
    items: list[dict[str, Any]]
    page: int
    page_size: int
    total: int
