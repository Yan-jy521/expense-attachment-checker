"""扫描版 PDF（无文本层）走栅格化 + OCR 的测试。"""

from pathlib import Path

import pytest
from PIL import Image, ImageDraw, ImageFont

from app.services.files import save_upload, validate_upload
from app.services.invoice_parse import InvoiceFields
from app.services.ocr import OcrUnavailable, extract_text, recognize_invoice

FONT_CANDIDATES = [
    r"C:\Windows\Fonts\msyh.ttc",
    r"C:\Windows\Fonts\simsun.ttc",
    r"C:\Windows\Fonts\simhei.ttf",
]


def _font(size: int = 30) -> ImageFont.FreeTypeFont:
    for candidate in FONT_CANDIDATES:
        if Path(candidate).exists():
            return ImageFont.truetype(candidate, size)
    pytest.skip("没有中文字体，跳过扫描件 PDF 测试")


def _invoice_image(path: Path) -> None:
    font = _font(30)
    img = Image.new("RGB", (1240, 620), "white")
    draw = ImageDraw.Draw(img)
    lines = [
        "电子发票（增值税普通发票）",
        "发票号码：24312000000099887766",
        "开票日期：2026年11月20日",
        "购买方名称：示例科技有限公司",
        "销售方名称：某某酒店管理有限公司",
        "价税合计（小写）￥1,280.00",
    ]
    y = 40
    for line in lines:
        draw.text((60, y), line, fill="black", font=font)
        y += 90
    img.save(path)


def _scanned_pdf(tmp_path: Path) -> Path:
    """PIL 保存的 PDF 只含图像、没有文本层，正好模拟扫描件。"""
    image_path = tmp_path / "invoice.png"
    _invoice_image(image_path)
    pdf_path = tmp_path / "invoice.pdf"
    with Image.open(image_path) as img:
        img.convert("RGB").save(pdf_path, "PDF", resolution=150)
    return pdf_path


def test_pdf_without_text_layer_uses_ocr(tmp_path):
    pdf_path = _scanned_pdf(tmp_path)
    fields, text = recognize_invoice(pdf_path)
    assert isinstance(fields, InvoiceFields)
    assert fields.invoice_no == "24312000000099887766"
    assert fields.amount_cents == 128000
    assert "示例科技有限公司" in text


def test_pdf_text_extraction_path_skips_ocr(tmp_path, monkeypatch):
    """有文本层的 PDF 不应触发 OCR（识别函数被调用即失败）。"""
    pdf_path = tmp_path / "native.pdf"
    from app.services import ocr as ocr_module

    # 伪造一个文本层 PDF：用 pypdf 生成困难，这里直接打桩 _pdf_text
    monkeypatch.setattr(ocr_module, "_pdf_text", lambda path: "发票号码：24312000000099887766\n价税合计 ￥1,280.00")

    def boom(path):
        raise AssertionError("不应调用 OCR 引擎")

    monkeypatch.setattr(ocr_module, "get_engine", boom)
    text = extract_text(pdf_path)
    assert "24312000000099887766" in text


def test_validate_upload_accepts_pdf():
    validate_upload("invoice.pdf", "application/pdf", 1024)
    with pytest.raises(ValueError):
        validate_upload("invoice.docx", "application/msword", 1024)


def test_save_upload_makes_thumbnail_for_pdf(tmp_path):
    pdf_path = _scanned_pdf(tmp_path)
    data = pdf_path.read_bytes()
    stored, thumb = save_upload(data, "invoice.pdf", str(tmp_path / "uploads"))
    assert Path(stored).exists()
    assert Path(thumb).exists()
    with Image.open(thumb) as img:
        assert img.width <= 800 and img.height <= 800
