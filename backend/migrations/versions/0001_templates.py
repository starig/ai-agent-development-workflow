"""Create message templates and versioned activity."""

import sqlalchemy as sql
from alembic import op

revision = "0001"
down_revision = None

category = sql.Enum("MARKETING", "UTILITY", "AUTHENTICATION", name="category")
status = sql.Enum("DRAFT", "IN_REVIEW", "APPROVED", "REJECTED", "ARCHIVED", name="status")
action = sql.Enum(
    "CREATED", "UPDATED", "SUBMITTED", "APPROVED", "REJECTED", "REVISED", "ARCHIVED", name="action"
)


def upgrade() -> None:
    op.create_table(
        "templates",
        sql.Column("id", sql.Uuid, primary_key=True),
        sql.Column("name", sql.String(64), nullable=False),
        sql.Column("category", category, nullable=False),
        sql.Column("language", sql.String(2), nullable=False),
        sql.Column("body", sql.String(4096), nullable=False),
        sql.Column("variables", sql.ARRAY(sql.String(64)), nullable=False),
        sql.Column("status", status, nullable=False),
        sql.Column("version", sql.Integer, nullable=False),
        sql.Column("created_at", sql.DateTime(timezone=True), nullable=False),
        sql.Column("updated_at", sql.DateTime(timezone=True), nullable=False),
        sql.UniqueConstraint("name", "language", name="uq_template_language"),
    )
    op.create_table(
        "activities",
        sql.Column("id", sql.Uuid, primary_key=True),
        sql.Column(
            "template_id",
            sql.Uuid,
            sql.ForeignKey("templates.id", ondelete="CASCADE"),
            nullable=False,
        ),
        sql.Column("action", action, nullable=False),
        sql.Column("status", status, nullable=False),
        sql.Column("version", sql.Integer, nullable=False),
        sql.Column("created_at", sql.DateTime(timezone=True), nullable=False),
        sql.UniqueConstraint("template_id", "version"),
    )


def downgrade() -> None:
    op.drop_table("activities")
    op.drop_table("templates")
    for enum_type in (category, status, action):
        enum_type.drop(op.get_bind())
