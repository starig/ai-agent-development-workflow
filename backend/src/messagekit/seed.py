"""Install example data once per name and language, preserving local edits."""

import argparse
import asyncio
from datetime import timedelta
from typing import NamedTuple

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from .database import MessageTemplate, engine, sessions, utc_now
from .domain import Action, Category, Status, transition, variables_for
from .repository import save_with_event
from .schemas import TemplateCreate


class Example(NamedTuple):
    age_minutes: int
    name: str
    language: str
    category: Category
    status: Status
    body: str


EXAMPLES = [
    Example(
        3,
        "order_confirmation",
        "en",
        Category.UTILITY,
        Status.APPROVED,
        "Hello {{customer_name}}, your order {{order_id}} has been confirmed.\n\nYour estimated delivery date is {{delivery_date}}.",
    ),
    Example(
        18,
        "summer_sale",
        "en",
        Category.MARKETING,
        Status.DRAFT,
        "Hi {{first_name}}, our summer collection just landed. Save {{discount}}% with code {{promo_code}} until Sunday.",
    ),
    Example(
        42,
        "login_verification",
        "es",
        Category.AUTHENTICATION,
        Status.IN_REVIEW,
        "Tu código de acceso es {{code}}. Caduca en diez minutos. No lo compartas con nadie.",
    ),
    Example(
        88,
        "shipping_update",
        "fr",
        Category.UTILITY,
        Status.APPROVED,
        "Bonjour {{first_name}}, votre colis {{tracking_id}} est en route. Livraison prévue le {{delivery_date}}.",
    ),
    Example(
        170,
        "welcome_offer",
        "pt",
        Category.MARKETING,
        Status.REJECTED,
        "Olá {{first_name}}, aproveite {{discount}}% de desconto no seu primeiro pedido com o código {{code}}.",
    ),
    Example(
        265,
        "password_reset",
        "en",
        Category.AUTHENTICATION,
        Status.APPROVED,
        "Use {{code}} to reset your password. This code expires in 5 minutes. If you did not request it, ignore this message.",
    ),
    Example(
        715,
        "appointment_reminder",
        "de",
        Category.UTILITY,
        Status.DRAFT,
        "Hallo {{first_name}}, wir erinnern Sie an Ihren Termin am {{date}} um {{time}} Uhr.",
    ),
    Example(
        1510,
        "cart_reminder",
        "es",
        Category.MARKETING,
        Status.IN_REVIEW,
        "Hola {{first_name}}, guardamos los artículos de tu carrito hasta el {{date}}. Completa tu compra cuando quieras.",
    ),
    Example(
        1920,
        "payment_receipt",
        "en",
        Category.UTILITY,
        Status.APPROVED,
        "Thanks, {{customer_name}}. We received your payment of {{amount}} for invoice {{invoice_id}}.",
    ),
    Example(
        2390,
        "winter_clearance",
        "en",
        Category.MARKETING,
        Status.ARCHIVED,
        "Last days of our winter sale. Get {{discount}}% off selected items through {{date}}.",
    ),
    Example(
        3100,
        "order_confirmation",
        "es",
        Category.UTILITY,
        Status.APPROVED,
        "Hola {{customer_name}}, tu pedido {{order_id}} está confirmado. Entrega prevista para el {{delivery_date}}.",
    ),
    Example(
        3400,
        "account_recovery",
        "fr",
        Category.AUTHENTICATION,
        Status.DRAFT,
        "Votre code de récupération est {{code}}. Il est valable pendant 10 minutes.",
    ),
    Example(
        4450,
        "reservation_confirmed",
        "pt",
        Category.UTILITY,
        Status.APPROVED,
        "Olá {{first_name}}, confirmamos sua reserva para {{guests}} pessoas em {{date}} às {{time}}.",
    ),
    Example(
        5910,
        "loyalty_reward",
        "de",
        Category.MARKETING,
        Status.APPROVED,
        "Hallo {{first_name}}, Sie haben {{points}} Punkte gesammelt. Lösen Sie diese bis zum {{date}} ein.",
    ),
    Example(
        7600,
        "delivery_rescheduled",
        "en",
        Category.UTILITY,
        Status.REJECTED,
        "Your delivery has been rescheduled to {{date}} between {{start_time}} and {{end_time}}. Please confirm the new time.",
    ),
    Example(
        8850,
        "new_device_alert",
        "en",
        Category.AUTHENTICATION,
        Status.ARCHIVED,
        "Your code to sign in on {{device}} is {{code}}. Never share this code.",
    ),
    Example(
        10140,
        "subscription_renewal",
        "fr",
        Category.UTILITY,
        Status.IN_REVIEW,
        "Bonjour {{first_name}}, votre abonnement sera renouvelé le {{date}} pour un montant de {{amount}}.",
    ),
    Example(
        14550,
        "restock_notification",
        "en",
        Category.MARKETING,
        Status.DRAFT,
        "Good news, {{first_name}}. The {{product_name}} you saved is back in stock.",
    ),
]


HISTORY = {
    Status.DRAFT: (),
    Status.APPROVED: (Action.SUBMITTED, Action.APPROVED),
    Status.IN_REVIEW: (Action.SUBMITTED,),
    Status.REJECTED: (Action.SUBMITTED, Action.REJECTED),
    Status.ARCHIVED: (Action.SUBMITTED, Action.APPROVED, Action.ARCHIVED),
}


async def install_examples(session: AsyncSession, *, if_empty: bool) -> None:
    if if_empty and await session.scalar(select(MessageTemplate.id).limit(1)):
        return
    now = utc_now()
    present = set(
        (await session.execute(select(MessageTemplate.name, MessageTemplate.language))).tuples()
    )
    for example in EXAMPLES:
        if (example.name, example.language) in present:
            continue
        payload = TemplateCreate(
            name=example.name,
            language=example.language,
            category=example.category,
            body=example.body,
        )
        actions = HISTORY[example.status]
        interval = timedelta(hours=2, minutes=15)
        start = now - timedelta(minutes=example.age_minutes) - interval * len(actions)
        template = MessageTemplate(
            **payload.model_dump(),
            variables=variables_for(payload.body),
            created_at=start,
            updated_at=start,
        )
        await save_with_event(session, template, Action.CREATED)
        for action in actions:
            template.status = transition(template.status, action)
            template.updated_at += interval
            await save_with_event(session, template, action)


async def seed(*, if_empty: bool) -> None:
    try:
        async with sessions.begin() as session:
            await install_examples(session, if_empty=if_empty)
    finally:
        await engine.dispose()


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--if-empty",
        action="store_true",
        help="Skip the entire import if any template already exists.",
    )
    asyncio.run(seed(if_empty=parser.parse_args().if_empty))
