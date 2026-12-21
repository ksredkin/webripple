from enum import StrEnum


class ProviderType(StrEnum):
    GENERIC_HTML = "generic_html"


class MonitorObservationStatus(StrEnum):
    SUCCESS = "success"
    ERROR = "error"


class OutboxStatus(StrEnum):
    PENDING = "pending"
    PROCESSING = "processing"
    SENT = "sent"
    DEAD = "dead"


class RuleType(StrEnum):
    CHANGED = "changed"
