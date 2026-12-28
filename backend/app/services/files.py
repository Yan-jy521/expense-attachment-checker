import uuid
from pathlib import Path

from PIL import Image

ALLOWED_EXT = {".jpg", ".jpeg", ".png", ".webp", ".pdf"}
ALLOWED_MIME = {"image/jpeg", "image/png", "image/webp", "application/pdf"}
MAX_SIZE = 8 * 1024 * 1024

FORMAT_BY_EXT = {".jpg": "JPEG", ".jpeg": "JPEG", ".png": "PNG", ".webp": "WEBP"}


def validate_upload(filename: str, content_type: str, size: int) -> None:
    ext = Path(filename or "").suffix.lower()
    if ext not in ALLOWED_EXT or content_type not in ALLOWED_MIME:
        raise ValueError("只支持 jpg / png / webp 图片或 pdf 文件")
    if size > MAX_SIZE:
        raise ValueError("文件不能超过 8MB")


def _pdf_first_page_image(path: Path, max_side: int = 800) -> Image.Image:
    """用 PyMuPDF 把 PDF 首页渲染成图片（用于缩略图/扫描件 OCR）。"""
    import pymupdf

    doc = pymupdf.open(str(path))
    try:
        page = doc[0]
        pix = page.get_pixmap(dpi=120)
        img = Image.frombytes("RGB", (pix.width, pix.height), pix.samples)
    finally:
        doc.close()
    img.thumbnail((max_side, max_side))
    return img


def save_upload(data: bytes, filename: str, upload_dir: str) -> tuple[str, str]:
    root = Path(upload_dir)
    root.mkdir(parents=True, exist_ok=True)
    ext = Path(filename or "").suffix.lower()
    name = uuid.uuid4().hex
    path = root / f"{name}{ext}"
    thumb = root / f"{name}_thumb{ext}"
    path.write_bytes(data)
    try:
        if ext == ".pdf":
            thumb = root / f"{name}_thumb.png"
            _pdf_first_page_image(path).convert("RGB").save(thumb, format="PNG")
        else:
            with Image.open(path) as img:
                img.load()
                img.thumbnail((800, 800))
                if img.mode not in ("RGB", "RGBA"):
                    img = img.convert("RGB")
                img.save(thumb, format=FORMAT_BY_EXT.get(ext, "PNG"))
    except Exception as exc:  # noqa: BLE001 - 统一转成 400
        path.unlink(missing_ok=True)
        thumb.unlink(missing_ok=True)
        raise ValueError("文件无法解析") from exc
    return str(path), str(thumb)
