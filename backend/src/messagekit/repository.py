from uuid import UUID

from sqlalchemy import func, or_, select
from sqlalchemy.ext.asyncio import AsyncSession

from .database import Activity, MessageTemplate
from .domain import Action, TemplateError
from .schemas import TemplateQuery


async def get_template(session: AsyncSession, template_id: UUID) -> MessageTemplate:
    template = await session.get(MessageTemplate, template_id)
    if template is None:
        raise TemplateError("not_found", "Template not found.")
    return template


async def find_templates(
    session: AsyncSession, query: TemplateQuery
) -> tuple[list[MessageTemplate], int]:
    statement = select(MessageTemplate)
    for field in ("category", "language", "status"):
        value = getattr(query, field)
        if value is not None:
            statement = statement.where(getattr(MessageTemplate, field) == value)
    if query.q:
        statement = statement.where(
            or_(
                MessageTemplate.name.icontains(query.q, autoescape=True),
                MessageTemplate.body.icontains(query.q, autoescape=True),
            )
        )
    count = await session.scalar(select(func.count()).select_from(statement.subquery()))
    column = MessageTemplate.updated_at if query.sort == "updated_at" else MessageTemplate.name
    order = column.desc() if query.order == "desc" else column.asc()
    statement = (
        statement.order_by(order, MessageTemplate.id)
        .offset((query.page - 1) * query.page_size)
        .limit(query.page_size)
    )
    return list(await session.scalars(statement)), count or 0


async def get_activity(session: AsyncSession, template_id: UUID) -> list[Activity]:
    await get_template(session, template_id)
    statement = (
        select(Activity)
        .where(Activity.template_id == template_id)
        .order_by(Activity.version.desc())
    )
    return list(await session.scalars(statement))


async def save_with_event(session: AsyncSession, template: MessageTemplate, action: Action) -> None:
    # Flush first so the version predicate wins or fails before inserting its unique event.
    session.add(template)
    await session.flush()
    session.add(
        Activity(
            template_id=template.id,
            action=action,
            status=template.status,
            version=template.version,
            created_at=template.updated_at,
        )
    )
    await session.flush()
