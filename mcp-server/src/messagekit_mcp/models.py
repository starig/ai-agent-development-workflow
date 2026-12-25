"""Wire projections checked against the committed API contract in tests/test_contract.py."""

from datetime import datetime
from typing import Annotated, Literal, TypedDict
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field, with_config

Category = Literal["MARKETING", "UTILITY", "AUTHENTICATION"]
Status = Literal["DRAFT", "IN_REVIEW", "APPROVED", "REJECTED", "ARCHIVED"]
Language = Annotated[str, Field(pattern=r"^[a-z]{2}$")]
Name = Annotated[str, Field(pattern=r"^[a-z][a-z0-9]*(_[a-z0-9]+)*$", max_length=64)]
Body = Annotated[str, Field(min_length=1, max_length=4096, pattern=r"^[^\x00]*$")]
Version = Annotated[int, Field(ge=1, strict=True, description="Version from the latest read")]


@with_config(ConfigDict(extra="forbid", json_schema_extra={"minProperties": 1}))
class Changes(TypedDict, total=False):
    name: Name
    category: Category
    language: Language
    body: Body


class Template(BaseModel):
    id: UUID
    name: str
    category: Category
    language: str
    body: str
    variables: list[str]
    status: Status
    version: int
    created_at: datetime
    updated_at: datetime


class Page(BaseModel):
    items: list[Template]
    total: int
    page: int
    page_size: int


class Preview(BaseModel):
    rendered: str


class Activity(BaseModel):
    id: UUID
    action: Literal[
        "CREATED", "UPDATED", "SUBMITTED", "APPROVED", "REJECTED", "REVISED", "ARCHIVED"
    ]
    status: Status
    version: int
    created_at: datetime


class History(BaseModel):
    items: list[Activity]
