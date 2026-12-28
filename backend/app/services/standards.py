from dataclasses import dataclass


@dataclass(frozen=True)
class StandardWarning:
    code: str
    message: str


def check_standards(
    *,
    trip_days: int,
    hotel_nights: int,
    hotel_total_cents: int,
    amount_cents: int,
    people: int,
    hotel_limit_cents: int,
    entertainment_limit_cents: int,
    days_check_enabled: bool,
    has_entertainment: bool = False,
) -> list[StandardWarning]:
    out: list[StandardWarning] = []
    if days_check_enabled and hotel_nights > trip_days:
        out.append(
            StandardWarning(
                code="nights_gt_days",
                message=f"住宿 {hotel_nights} 晚，超过出差天数 {trip_days} 天",
            )
        )
    if hotel_nights > 0 and hotel_total_cents / hotel_nights > hotel_limit_cents:
        avg = hotel_total_cents / hotel_nights
        over = hotel_total_cents - hotel_limit_cents * hotel_nights
        out.append(
            StandardWarning(
                code="hotel_over_limit",
                message=(
                    f"住宿均价 {avg / 100:.0f} 元/晚，超过上限 "
                    f"{hotel_limit_cents / 100:.0f} 元/晚（超 {over / 100:.0f} 元 × {hotel_nights} 晚）"
                ),
            )
        )
    if has_entertainment and people > 0 and amount_cents / people > entertainment_limit_cents:
        out.append(
            StandardWarning(
                code="entertainment_over_limit",
                message=(
                    f"人均 {amount_cents / people / 100:.0f} 元，超过上限 "
                    f"{entertainment_limit_cents / 100:.0f} 元"
                ),
            )
        )
    return out
