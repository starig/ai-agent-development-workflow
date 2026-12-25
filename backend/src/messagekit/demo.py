"""Local review simulator. No provider credentials or outbound requests."""

from uuid import UUID

from fastapi import APIRouter

from . import service
from .domain import Action
from .routes import Session
from .schemas import TemplateRead, VersionRequest

router = APIRouter()


@router.post("/{template_id}/demo/approve", tags=["Demo provider"])
async def approve_template(
    session: Session, template_id: UUID, payload: VersionRequest
) -> TemplateRead:
    return TemplateRead.model_validate(
        await service.change(session, template_id, payload.version, Action.APPROVED)
    )


@router.post("/{template_id}/demo/reject", tags=["Demo provider"])
async def reject_template(
    session: Session, template_id: UUID, payload: VersionRequest
) -> TemplateRead:
    return TemplateRead.model_validate(
        await service.change(session, template_id, payload.version, Action.REJECTED)
    )
