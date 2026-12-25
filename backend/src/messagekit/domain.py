import re
from enum import StrEnum


class Category(StrEnum):
    MARKETING = "MARKETING"
    UTILITY = "UTILITY"
    AUTHENTICATION = "AUTHENTICATION"


class Status(StrEnum):
    DRAFT = "DRAFT"
    IN_REVIEW = "IN_REVIEW"
    APPROVED = "APPROVED"
    REJECTED = "REJECTED"
    ARCHIVED = "ARCHIVED"


class Action(StrEnum):
    CREATED = "CREATED"
    UPDATED = "UPDATED"
    SUBMITTED = "SUBMITTED"
    APPROVED = "APPROVED"
    REJECTED = "REJECTED"
    REVISED = "REVISED"
    ARCHIVED = "ARCHIVED"


class TemplateError(Exception):
    def __init__(self, code: str, message: str) -> None:
        super().__init__(message)
        self.code = code


NAME_PATTERN = r"^[a-z][a-z0-9]*(_[a-z0-9]+)*$"
PLACEHOLDER = re.compile(r"\{\{([^{}]*)\}\}")


def variables_for(body: str) -> list[str]:
    if not body.strip():
        raise ValueError("Message body cannot be blank.")
    remainder = PLACEHOLDER.sub("", body)
    names = PLACEHOLDER.findall(body)
    if (
        "{" in remainder
        or "}" in remainder
        or any(len(name) > 64 or not re.fullmatch(NAME_PATTERN, name) for name in names)
    ):
        raise ValueError("Use variables like {{customer_name}} with up to 64 characters.")
    return list(dict.fromkeys(names))


def render(body: str, values: dict[str, str]) -> str:
    expected = set(variables_for(body))
    missing = sorted(expected - values.keys())
    unknown = sorted(values.keys() - expected)
    if missing:
        raise TemplateError("validation_error", f"Missing samples for {', '.join(missing)}.")
    if unknown:
        raise TemplateError("validation_error", "Unexpected sample variables.")
    if any(not value.strip() for value in values.values()):
        raise TemplateError("validation_error", "Sample values cannot be blank.")
    return PLACEHOLDER.sub(lambda match: values[match.group(1)], body)


_TRANSITIONS = {
    (Status.DRAFT, Action.UPDATED): Status.DRAFT,
    (Status.DRAFT, Action.SUBMITTED): Status.IN_REVIEW,
    (Status.IN_REVIEW, Action.APPROVED): Status.APPROVED,
    (Status.IN_REVIEW, Action.REJECTED): Status.REJECTED,
    (Status.REJECTED, Action.REVISED): Status.DRAFT,
    (Status.DRAFT, Action.ARCHIVED): Status.ARCHIVED,
    (Status.APPROVED, Action.ARCHIVED): Status.ARCHIVED,
    (Status.REJECTED, Action.ARCHIVED): Status.ARCHIVED,
}


def transition(status: Status, action: Action) -> Status:
    target = _TRANSITIONS.get((status, action))
    if target is None:
        raise TemplateError("invalid_transition", f"A template in {status} cannot be {action}.")
    return target
