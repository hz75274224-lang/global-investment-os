"""Decision-record completeness checks for the five core questions."""
from __future__ import annotations

REQUIRED_FIELDS = (
    "what",            # 买什么
    "why",             # 为什么买
    "price",           # 什么价格值得买
    "position_size",   # 买多少（由用户确认）
    "exit_rule",       # 什么情况下卖出或停止
    "risks",
    "counter_evidence",
    "sources",
    "review_date",
)


def missing_decision_fields(record: dict[str, object]) -> list[str]:
    missing: list[str] = []
    for field in REQUIRED_FIELDS:
        value = record.get(field)
        if value is None or (isinstance(value, str) and not value.strip()) or value == []:
            missing.append(field)
    return missing


def is_decision_ready(record: dict[str, object]) -> bool:
    """Ready for human review only; never an instruction to trade."""
    return not missing_decision_fields(record)
