from app.services.standards import check_standards


def kw(**x):
    base = dict(
        trip_days=4,
        hotel_nights=3,
        hotel_total_cents=144000,
        amount_cents=144000,
        people=1,
        hotel_limit_cents=48000,
        entertainment_limit_cents=15000,
        days_check_enabled=True,
        has_entertainment=False,
    )
    base.update(x)
    return base


def test_nights_not_more_than_days():
    out = check_standards(**kw(trip_days=2, hotel_nights=3))
    assert any(w.code == "nights_gt_days" for w in out)


def test_days_check_can_be_disabled():
    out = check_standards(**kw(trip_days=2, hotel_nights=3, days_check_enabled=False))
    assert not any(w.code == "nights_gt_days" for w in out)


def test_hotel_over_limit_uses_per_night_price():
    out = check_standards(**kw(hotel_total_cents=156000, hotel_nights=3))
    assert any(w.code == "hotel_over_limit" for w in out)


def test_zero_nights_no_division_error():
    out = check_standards(**kw(hotel_nights=0, hotel_total_cents=0))
    assert not any(w.code == "hotel_over_limit" for w in out)


def test_entertainment_per_person():
    out = check_standards(**kw(amount_cents=60000, people=3, has_entertainment=True))
    assert any(w.code == "entertainment_over_limit" for w in out)


def test_non_entertainment_skips_per_person_limit():
    out = check_standards(**kw(amount_cents=60000, people=3))
    assert not any(w.code == "entertainment_over_limit" for w in out)
