from typing import Generic, TypeVar

from fastapi import Query
from pydantic import BaseModel, Field

T = TypeVar('T')


class PaginationParams(BaseModel):
    """Standard pagination parameters."""
    skip: int = Field(0, ge=0, description="Number of items to skip")
    limit: int = Field(100, ge=1, le=1000, description="Maximum items to return")


class PaginatedResponse(BaseModel, Generic[T]):
    """Generic paginated response."""
    items: list[T] = Field(default_factory=list)
    total: int = Field(..., description="Total number of items")
    skip: int = Field(..., ge=0)
    limit: int = Field(..., ge=1)

    class Config:
        json_schema_extra = {
            "example": {
                "items": [],
                "total": 0,
                "skip": 0,
                "limit": 100
            }
        }


def get_pagination_params(
        skip: int = Query(0, ge=0, description="Number of items to skip"),
        limit: int = Query(100, ge=1, le=1000, description="Maximum items to return")
) -> PaginationParams:
    """FastAPI dependency to get pagination parameters."""
    return PaginationParams(skip=skip, limit=limit)
