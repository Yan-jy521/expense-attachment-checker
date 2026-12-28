"""本地 OCR（RapidOCR/ONNXRuntime）与发票识别封装。

- 引擎懒加载，未安装 rapidocr_onnxruntime 时给出明确错误，不影响其它接口。
- PDF：优先抽文本层（数电票原生 PDF 直接可读）；扫描件没有文本层时
  用 PyMuPDF 把前两页渲染成图片再走 OCR。
"""

from __future__ import annotations

import logging
import tempfile
from functools import lru_cache
from pathlib import Path

from app.services.invoice_parse import InvoiceFields, parse_invoice_fields

logger = logging.getLogger(__name__)

# 文本层少于这个长度就认为是没有文本层的扫描件，转图片 OCR
MIN_PDF_TEXT_CHARS = 30
MAX_PDF_OCR_PAGES = 2
PDF_OCR_DPI = 200


class OcrUnavailable(RuntimeError):
    """OCR 引擎不可用（未安装依赖或模型加载失败）。"""


@lru_cache(maxsize=1)
def get_engine():
    try:
        from rapidocr_onnxruntime import RapidOCR
    except Exception as exc:  # pragma: no cover - 依赖缺失时的兜底
        raise OcrUnavailable(f"RapidOCR 未安装：{exc}") from exc
    return RapidOCR()


def _pdf_text(path: Path) -> str:
    try:
        from pypdf import PdfReader
    except Exception as exc:  # pragma: no cover
        raise OcrUnavailable(f"pypdf 未安装：{exc}") from exc
    reader = PdfReader(str(path))
    pages = [(page.extract_text() or "") for page in reader.pages]
    return "\n".join(pages)


def _render_pdf_pages(path: Path, max_pages: int = MAX_PDF_OCR_PAGES) -> list[Path]:
    """把 PDF 前几页渲染成临时 PNG，供 OCR 使用；调用方负责删除。"""
    import pymupdf

    doc = pymupdf.open(str(path))
    pages: list[Path] = []
    try:
        for page in list(doc)[:max_pages]:
            pix = page.get_pixmap(dpi=PDF_OCR_DPI)
            tmp = tempfile.NamedTemporaryFile(suffix=".png", delete=False)
            tmp.write(pix.tobytes("png"))
            tmp.close()
            pages.append(Path(tmp.name))
    finally:
        doc.close()
    return pages


def _ocr_image(path: Path) -> list[str]:
    engine = get_engine()
    result, _elapse = engine(str(path))
    if not result:
        return []
    return [str(item[1]) for item in result if len(item) > 1]


def extract_text(file_path: str | Path) -> str:
    """把图片/PDF 识别成纯文本（按行拼接）。"""
    path = Path(file_path)
    if path.suffix.lower() == ".pdf":
        try:
            text = _pdf_text(path)
        except Exception:  # noqa: BLE001 - 加密/损坏 PDF 走渲染兜底
            logger.warning("PDF 文本层读取失败，尝试渲染：%s", path)
            text = ""
        if len(text.strip()) >= MIN_PDF_TEXT_CHARS:
            return text
        pages = _render_pdf_pages(path)
        try:
            lines: list[str] = []
            for page in pages:
                lines.extend(_ocr_image(page))
            return "\n".join(lines) or text
        finally:
            for page in pages:
                page.unlink(missing_ok=True)
    return "\n".join(_ocr_image(path))


def recognize_invoice(file_path: str | Path) -> tuple[InvoiceFields, str]:
    """识别发票文件，返回（结构化字段，原始文本）。识别失败抛 OcrUnavailable/异常。"""
    text = extract_text(file_path)
    lines = [line for line in text.splitlines() if line.strip()]
    return parse_invoice_fields(lines), text
