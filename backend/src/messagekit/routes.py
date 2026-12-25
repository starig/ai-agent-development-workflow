from typing import Annotated
from uuid import UUID

from fastapi import APIRouter, Depends, Query
from sqlalchemy.ext.asyncio import AsyncSession

from . import repository, service
from .database import session_scope
from .domain import Action, render
from .schemas import (
    ActivityRead,
    ErrorResponse,
    PreviewRead,
    PreviewRequest,
    TemplateCreate,
    TemplatePage,
    TemplateQuery,
    TemplateRead,
    TemplateUpdate,
    VersionRequest,
)

router = APIRouter(
    prefix="/api/v1/templates",
    tags=["Templates"],
    responses={code: {"model": ErrorResponse} for code in (404, 409, 422, 503)},
)
Session = Annotated[AsyncSession, Depends(session_scope)]


@router.get("")
async def list_templates(
    session: Session, query: Annotated[TemplateQuery, Query()]
) -> TemplatePage:
    templates, total = await repository.find_templates(session, query)
    return TemplatePage(
        items=[TemplateRead.model_validate(template) for template in templates],
        total=total,
        page=query.page,
        page_size=query.page_size,
    )


@router.post("", status_code=201)
async def create_template(session: Session, payload: TemplateCreate) -> TemplateRead:
    return TemplateRead.model_validate(await service.create(session, payload))


@router.get("/{template_id}")
async def get_template(session: Session, template_id: UUID) -> TemplateRead:
    return TemplateRead.model_validate(await repository.get_template(session, template_id))


@router.patch("/{template_id}")
async def update_template(
    session: Session, template_id: UUID, payload: TemplateUpdate
) -> TemplateRead:
    return TemplateRead.model_validate(
        await service.change(session, template_id, payload.version, Action.UPDATED, payload)
    )


@router.delete("/{template_id}", status_code=204)
async def delete_template(
    session: Session, template_id: UUID, version: Annotated[int, Query(ge=1)]
) -> None:
    await service.delete(session, template_id, version)


@router.post("/{template_id}/preview")
async def preview_template(
    session: Session, template_id: UUID, payload: PreviewRequest
) -> PreviewRead:
    template = await repository.get_template(session, template_id)
    return PreviewRead(rendered=render(template.body, payload.values))


@router.get("/{template_id}/activity")
async def get_template_activity(session: Session, template_id: UUID) -> list[ActivityRead]:
    return [
        ActivityRead.model_validate(event)
        for event in await repository.get_activity(session, template_id)
    ]


@router.post("/{template_id}/submit")
async def submit_template(
    session: Session, template_id: UUID, payload: VersionRequest
) -> TemplateRead:
    return TemplateRead.model_validate(
        await service.change(session, template_id, payload.version, Action.SUBMITTED)
    )


@router.post("/{template_id}/archive")
async def archive_template(
    session: Session, template_id: UUID, payload: VersionRequest
) -> TemplateRead:
    return TemplateRead.model_validate(
        await service.change(session, template_id, payload.version, Action.ARCHIVED)
    )


@router.post("/{template_id}/revise")
async def revise_template(
    session: Session, template_id: UUID, payload: VersionRequest
) -> TemplateRead:
    return TemplateRead.model_validate(
        await service.change(session, template_id, payload.version, Action.REVISED)
    )
