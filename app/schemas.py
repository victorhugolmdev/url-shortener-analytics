from datetime import datetime
from typing import List, Optional
from pydantic import BaseModel, ConfigDict, Field, field_validator


class LinkCreate(BaseModel):
    original_url: str = Field(..., min_length=5, max_length=2048)
    custom_code: Optional[str] = Field(
        default=None,
        min_length=3,
        max_length=24,
        pattern=r"^[a-zA-Z0-9_-]+$",
    )

    @field_validator("original_url")
    @classmethod
    def validate_url(cls, value: str) -> str:
        cleaned = value.strip()
        if not (cleaned.startswith("http://") or cleaned.startswith("https://")):
            raise ValueError("A URL deve começar com http:// ou https://")
        return cleaned


class LinkResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    code: str
    original_url: str
    total_clicks: int
    created_at: datetime


class ClickEventItem(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    clicked_at: datetime
    user_agent: Optional[str]
    referrer: Optional[str]


class LinkStatsResponse(BaseModel):
    code: str
    original_url: str
    total_clicks: int
    created_at: datetime
    clicks_by_day: dict[str, int]
    top_referrers: dict[str, int]
    recent_clicks: List[ClickEventItem]