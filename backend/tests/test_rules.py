from app.services.rules import EvalContext, RuleInput, evaluate, required_count


def rule(**kw):
    base = dict(
        attach_key="hotel",
        attach_name="住宿发票",
        min_count=1,
        allow_later=False,
        require_upload=False,
        depends_on="none",
    )
    base.update(kw)
    return RuleInput(**base)


def test_nights_multiplies_count():
    assert required_count(rule(depends_on="nights"), EvalContext(hotel_nights=3)) == 3


def test_zero_nights_means_zero_required():
    assert required_count(rule(depends_on="nights"), EvalContext(hotel_nights=0)) == 0


def test_people_multiplies_count():
    assert (
        required_count(rule(depends_on="people", min_count=1), EvalContext(people=4))
        == 4
    )


def test_missing_reports_gap_and_reason():
    out = evaluate(
        [rule(depends_on="nights")], {"hotel": 1}, EvalContext(hotel_nights=3)
    )
    assert len(out) == 1
    assert (out[0].required, out[0].present) == (3, 1)
    assert "2" in out[0].reason


def test_allow_later_still_reported_but_marked():
    out = evaluate([rule(min_count=1, allow_later=True)], {}, EvalContext())
    assert out[0].allow_later is True


def test_negative_present_clamped_to_zero():
    out = evaluate([rule(min_count=2)], {"hotel": -5}, EvalContext())
    assert out[0].present == 0
