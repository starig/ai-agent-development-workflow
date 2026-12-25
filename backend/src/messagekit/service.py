from collections.abc import AsyncIterator
from contextlib import asynccontextmanager
from uuid import UUID

from psycopg.errors import UniqueViolation
from sqlalchemy.exc import IntegrityError
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm.exc import StaleDataError

from . import repository
from .database import MessageTemplate, utc_now
from .domain import Action, Status, TemplateError, transition, variables_for
from .schemas import TemplateCreate, TemplateUpdate


def stale_version() -> TemplateError:
    return TemplateError("version_conflict", "This template changed. Reload the latest version.")


@asynccontextmanager
async def transaction(session: AsyncSession) -> AsyncIterator[None]:
    try:
        async with session.begin():
            yield
    except StaleDataError as error:
        raise stale_version() from error
    except IntegrityError as error:
        if (
            isinstance(error.orig, UniqueViolation)
            and error.orig.diag.constraint_name == "uq_template_language"
        ):
            raise TemplateError(
                "duplicate_name", "This name already exists in this language."
            ) from error
        raise


async def create(session: AsyncSession, payload: TemplateCreate) -> MessageTemplate:
    async with transaction(session):
        template = MessageTemplate(**payload.model_dump(), variables=variables_for(payload.body))
        await repository.save_with_event(session, template, Action.CREATED)
    return template


async def current(session: AsyncSession, template_id: UUID, version: int) -> MessageTemplate:
    template = await repository.get_template(session, template_id)
    if template.version != version:
        raise stale_version()
    return template


async def change(
    session: AsyncSession,
    template_id: UUID,
    version: int,
    action: Action,
    changes: TemplateUpdate | None = None,
) -> MessageTemplate:
    async with transaction(session):
        template = await current(session, template_id, version)
        template.status = transition(template.status, action)
        if changes is not None:
            for field, value in changes.model_dump(exclude_unset=True, exclude={"version"}).items():
                setattr(template, field, value)
            template.variables = variables_for(template.body)
        template.updated_at = utc_now()
        await repository.save_with_event(session, template, action)
    return template


async def delete(session: AsyncSession, template_id: UUID, version: int) -> None:
    async with transaction(session):
        template = await current(session, template_id, version)
        if template.status != Status.DRAFT:
            raise TemplateError("invalid_transition", "Only drafts can be deleted.")
        await session.delete(template)
