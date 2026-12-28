from dataclasses import dataclass


@dataclass(frozen=True)
class RuleInput:
    attach_key: str
    attach_name: str
    min_count: int = 1
    allow_later: bool = False
    require_upload: bool = False
    depends_on: str = "none"


@dataclass(frozen=True)
class EvalContext:
    trip_days: int = 0
    hotel_nights: int = 0
    people: int = 1


@dataclass(frozen=True)
class MissingItem:
    attach_key: str
    attach_name: str
    required: int
    present: int
    allow_later: bool
    reason: str


def required_count(rule: RuleInput, ctx: EvalContext) -> int:
    """depends_on 触发时取上下文数量乘 min_count；未触发（如 0 晚）则为 0。"""
    if rule.depends_on == "nights":
        base = ctx.hotel_nights
    elif rule.depends_on == "people":
        base = ctx.people
    elif rule.depends_on == "days":
        base = ctx.trip_days
    elif rule.depends_on == "none":
        base = 1
    else:
        base = 0
    return max(0, int(base) * int(rule.min_count or 0))


def evaluate(
    rules: list[RuleInput], present: dict[str, int], ctx: EvalContext
) -> list[MissingItem]:
    out: list[MissingItem] = []
    for rule in rules:
        required = required_count(rule, ctx)
        if required <= 0:
            continue
        have = max(0, int(present.get(rule.attach_key) or 0))
        if have >= required:
            continue
        out.append(
            MissingItem(
                attach_key=rule.attach_key,
                attach_name=rule.attach_name,
                required=required,
                present=have,
                allow_later=rule.allow_later,
                reason=f"{rule.attach_name}需 {required} 份，已附 {have} 份，缺 {required - have} 份",
            )
        )
    return out
