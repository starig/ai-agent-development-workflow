from datetime import datetime
from typing import Annotated, Literal, Self
from uuid import UUID

from pydantic import AfterValidator, BaseModel, ConfigDict, Field, model_validator
from pydantic.json_schema import SkipJsonSchema

from .domain import NAME_PATTERN, Action, Category, Status, variables_for


def valid_body(body: str) -> str:
    variables_for(body)
    return body


Name = Annotated[str, Field(pattern=NAME_PATTERN, max_length=64)]
Language = Annotated[str, Field(pattern=r"^[a-z]{2}$")]
Body = Annotated[
    str, Field(min_length=1, max_length=4096, pattern=r"^[^\x00]*$"), AfterValidator(valid_body)
]
Version = Annotated[int, Field(ge=1, strict=True)]


class RequestModel(BaseModel):
    model_config = ConfigDict(extra="forbid")


class TemplateCreate(RequestModel):
    name: Name
    category: Category
    language: Language
    body: Body


class VersionRequest(RequestModel):
    version: Version


class TemplateUpdate(VersionRequest):
    model_config = ConfigDict(json_schema_extra={"minProperties": 2})
    name: Name | SkipJsonSchema[None] = Field(default_factory=lambda: None)
    category: Category | SkipJsonSchema[None] = Field(default_factory=lambda: None)
    language: Language | SkipJsonSchema[None] = Field(default_factory=lambda: None)
    body: Body | SkipJsonSchema[None] = Field(default_factory=lambda: None)

    @model_validator(mode="after")
    def check_changes(self) -> Self:
        changes = self.model_fields_set - {"version"}
        if not changes or any(getattr(self, field) is None for field in changes):
            raise ValueError("Provide at least one change and omit unused fields instead of null.")
        return self


class TemplateRead(TemplateCreate):
    model_config = ConfigDict(from_attributes=True)
    id: UUID
    variables: list[str]
    status: Status
    version: int
    created_at: datetime
    updated_at: datetime


class ActivityRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: UUID
    action: Action
    status: Status
    version: int
    created_at: datetime


class TemplateQuery(RequestModel):
    q: str | None = Field(default=None, max_length=4096, pattern=r"^[^\x00]*$")
    status: Status | None = None
    category: Category | None = None
    language: Language | None = None
    page: int = Field(default=1, ge=1, le=2147483647)
    page_size: int = Field(default=10, ge=1, le=100)
    sort: Literal["updated_at", "name"] = "updated_at"
    order: Literal["desc", "asc"] = "desc"


class TemplatePage(BaseModel):
    items: list[TemplateRead]
    total: int
    page: int
    page_size: int


class PreviewRequest(RequestModel):
    values: dict[str, str]


class PreviewRead(BaseModel):
    rendered: str


class ErrorDetail(BaseModel):
    code: str
    message: str


class ErrorResponse(BaseModel):
    error: ErrorDetail
