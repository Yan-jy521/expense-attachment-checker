"""发票字段解析：把 OCR/PDF 抽出的文本行解析成结构化字段。

规则全部是启发式，但不依赖任何外部服务，便于单测覆盖。
"""

from __future__ import annotations

import re
from dataclasses import dataclass
from datetime import date

# 全角字符 → 半角，含全角数字、冒号、逗号、括号、货币符号
_FULLWIDTH = str.maketrans(
    {
        **{chr(0xFF10 + i): str(i) for i in range(10)},
        "：": ":",
        "，": ",",
        "（": "(",
        "）": ")",
        "￥": "¥",
        "．": ".",
        "－": "-",
        "　": " ",
    }
)

_DATE_PATTERNS = (
    re.compile(r"(\d{4})\s*年\s*(\d{1,2})\s*月\s*(\d{1,2})\s*日"),
    re.compile(r"(\d{4})[-/.](\d{1,2})[-/.](\d{1,2})"),
)

_INVOICE_NO_PATTERNS = (
    re.compile(r"发票号码\s*:?\s*([0-9][0-9\s]{6,30}[0-9])"),
    re.compile(r"发票代码\s*:?\s*([0-9][0-9\s]{6,30}[0-9])"),
)

_BUYER_PATTERNS = (
    re.compile(r"购买方\s*(?:名称|全称)?\s*:?\s*([^\s:：,，;；]{2,60})"),
    re.compile(r"购\s*方\s*名\s*称\s*:?\s*([^\s:：,，;；]{2,60})"),
)

_SELLER_PATTERNS = (
    re.compile(r"销售方\s*(?:名称|全称)?\s*:?\s*([^\s:：,，;；]{2,60})"),
    re.compile(r"销\s*方\s*名\s*称\s*:?\s*([^\s:：,，;；]{2,60})"),
)

_AMOUNT_LABELS = ("价税合计", "小写", "合计金额", "金额合计", "总金额", "合计")


@dataclass(frozen=True)
class InvoiceFields:
    invoice_no: str = ""
    invoice_date: date | None = None
    buyer_name: str = ""
    seller_name: str = ""
    amount_cents: int | None = None

    def is_empty(self) -> bool:
        return not (
            self.invoice_no
            or self.invoice_date
            or self.buyer_name
            or self.seller_name
            or self.amount_cents
        )


def normalize_text(line: str) -> str:
    text = (line or "").translate(_FULLWIDTH)
    return re.sub(r"[ \t\u00a0]+", " ", text).strip()


def normalize_company_name(name: str) -> str:
    """公司名归一化：去空格、括号、常见分隔符，便于抬头比对。"""
    text = normalize_text(name)
    text = re.sub(r"[\s()\[\]{}（）【】《》·.,，、\-_]", "", text)
    return text


def parse_amount_cents(text: str) -> int | None:
    """从一段文字里取金额（元），返回分；取不到返回 None。"""
    if not text:
        return None
    normalized = normalize_text(text)
    # 优先取 ¥ 后面紧跟的数字；否则取任何数字串
    match = re.search(r"¥\s*([0-9][0-9,]*(?:\.[0-9]{1,2})?)", normalized)
    if match is None:
        match = re.search(r"([0-9][0-9,]*(?:\.[0-9]{1,2})?)", normalized)
    if match is None:
        return None
    raw = match.group(1).replace(",", "")
    try:
        value = float(raw)
    except ValueError:
        return None
    if value <= 0 or value > 100_000_000:
        return None
    return int(round(value * 100))


def _find_invoice_no(lines: list[str]) -> str:
    for line in lines:
        # OCR 常把字距拆开（"发 票 号 码 ： 2 4 3 …"），先去空白再匹配
        compact = re.sub(r"\s+", "", line)
        for pattern in _INVOICE_NO_PATTERNS:
            match = pattern.search(compact)
            if match:
                digits = re.sub(r"\s+", "", match.group(1))
                if len(digits) >= 8:
                    return digits
    return ""


def _find_date(lines: list[str]) -> date | None:
    for line in lines:
        for pattern in _DATE_PATTERNS:
            match = pattern.search(line)
            if match:
                try:
                    return date(int(match.group(1)), int(match.group(2)), int(match.group(3)))
                except ValueError:
                    continue
    return None


def _find_name(lines: list[str], patterns: tuple[re.Pattern[str], ...]) -> str:
    for line in lines:
        for pattern in patterns:
            match = pattern.search(line)
            if match:
                name = match.group(1).strip()
                name = re.sub(r"^(名称|全称)\s*:?\s*", "", name)
                if len(name) >= 2:
                    return name
    return ""


def _find_amount(lines: list[str]) -> int | None:
    # 按标签优先级找：价税合计 > 小写 > 金额合计/合计金额 > 合计
    for label in ("价税合计", "小写", "金额合计", "合计金额", "总金额", "合计"):
        for line in lines:
            if label in line:
                cents = parse_amount_cents(line)
                if cents:
                    return cents
    # 兜底：任何带 ¥ 的行，取最后一个（通常是合计）
    candidates = [parse_amount_cents(line) for line in lines if "¥" in line]
    candidates = [c for c in candidates if c]
    if candidates:
        return candidates[-1]
    return None


def parse_invoice_fields(lines: list[str]) -> InvoiceFields:
    """把 OCR 文本行解析成发票字段；识别不出就留空，不抛异常。"""
    normalized = [normalize_text(line) for line in lines if normalize_text(line)]
    if not normalized:
        return InvoiceFields()
    return InvoiceFields(
        invoice_no=_find_invoice_no(normalized),
        invoice_date=_find_date(normalized),
        buyer_name=_find_name(normalized, _BUYER_PATTERNS),
        seller_name=_find_name(normalized, _SELLER_PATTERNS),
        amount_cents=_find_amount(normalized),
    )
