from datetime import date

from app.services.invoice_parse import (
    InvoiceFields,
    normalize_company_name,
    parse_invoice_fields,
    parse_amount_cents,
)


def _lines(*items: str) -> list[str]:
    return list(items)


def test_parse_known_invoice_layout():
    lines = _lines(
        "电子发票（增值税普通发票）",
        "发票号码：24312000000099887766",
        "开票日期：2026年11月20日",
        "购买方名称：示例科技有限公司",
        "统一社会信用代码/纳税人识别号：91310000MA1FL0XX2Y",
        "销售方名称：某某酒店管理有限公司",
        "项目名称 住宿服务",
        "价税合计（大写）壹仟贰佰捌拾元整 （小写）￥1,280.00",
    )
    fields = parse_invoice_fields(lines)
    assert fields.invoice_no == "24312000000099887766"
    assert fields.invoice_date == date(2026, 11, 20)
    assert fields.buyer_name == "示例科技有限公司"
    assert fields.seller_name == "某某酒店管理有限公司"
    assert fields.amount_cents == 128000


def test_parse_extracts_amount_from_total_keyword_only():
    lines = _lines(
        "合计金额：100.00",
        "税额：6.00",
        "价税合计（小写）：￥106.00",
    )
    fields = parse_invoice_fields(lines)
    assert fields.amount_cents == 10600


def test_parse_handles_spaces_and_fullwidth_chars():
    lines = _lines(
        "发 票 号 码 ： 2 4 3 1 2 0 0 0 0 0 0 0 9 9 8 8 7 7 6 6",
        "开票日期: 2026-11-20",
        "购买方名称: 示例科技有限公司",
        "价税合计（小写）: 1,280.00",
    )
    fields = parse_invoice_fields(lines)
    assert fields.invoice_no == "24312000000099887766"
    assert fields.invoice_date == date(2026, 11, 20)
    assert fields.buyer_name == "示例科技有限公司"
    assert fields.amount_cents == 128000


def test_parse_returns_empty_fields_when_text_is_unrelated():
    fields = parse_invoice_fields(_lines("这是一张收据", "金额 50 元"))
    assert fields == InvoiceFields()


def test_amount_parser_variants():
    assert parse_amount_cents("￥1,280.00") == 128000
    assert parse_amount_cents("1280") == 128000
    assert parse_amount_cents("¥ 12.5") == 1250
    assert parse_amount_cents("价税合计（小写）￥106.00") == 10600
    assert parse_amount_cents("abc") is None


def test_normalize_company_name_ignores_spaces_and_brackets():
    assert normalize_company_name("示例 科技（上海）有限公司") == "示例科技上海有限公司"
    assert normalize_company_name("示例科技有限公司") == "示例科技有限公司"
    assert normalize_company_name("(示例)科技有限公司 ") == "示例科技有限公司"
