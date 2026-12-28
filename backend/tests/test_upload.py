import io

import pytest
from PIL import Image

from app.services.files import save_upload, validate_upload


def png_bytes(size=(1200, 900)):
    buf = io.BytesIO()
    Image.new("RGB", size, "white").save(buf, format="PNG")
    return buf.getvalue()


def test_reject_bad_type():
    with pytest.raises(ValueError):
        validate_upload("a.exe", "application/octet-stream", 100)


def test_reject_too_large():
    with pytest.raises(ValueError):
        validate_upload("a.png", "image/png", 9 * 1024 * 1024)


def test_save_makes_thumbnail(tmp_path):
    path, thumb = save_upload(png_bytes(), "a.png", str(tmp_path))
    assert path.endswith(".png") and thumb.endswith(".png")
    img = Image.open(thumb)
    assert max(img.size) <= 800
