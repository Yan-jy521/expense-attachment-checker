import io

from app.models import Company
from app.services.invoice_parse import InvoiceFields

PNG_1x1 = (
    b"\x89PNG\r\n\x1a\n\x00\x00\x00\rIHDR\x00\x00\x00\x01\x00\x00\x00\x01\x08\x06\x00\x00\x00"
    b"\x1f\x15\xc4\x89\x00\x00\x00\nIDATx\x9cc\x00\x01\x00\x00\x05\x00\x01\r\n-\xb4\x00\x00"
    b"\x00\x00IEND\xaeB`\x82"
)


def _upload(client, check_id, access, attach_key="hotel_invoice"):
    files = {"file": ("invoice.png", io.BytesIO(PNG_1x1), "image/png")}
    data = {"attach_key": attach_key}
    return client.post(
        f"/api/checks/{check_id}/attachments?access={access}", data=data, files=files
    )


def test_upload_runs_ocr_and_returns_fields(monkeypatch, client_admin, db):
    check_id, access = _make_check(client_admin, db)
    monkeypatch.setattr(
        "app.routers.checks.recognize_invoice",
        lambda path: (
            InvoiceFields(
                invoice_no="24312000000099887766",
                buyer_name="示例科技有限公司",
                amount_cents=128000,
            ),
            "发票号码：24312000000099887766\n购买方名称：示例科技有限公司\n价税合计 ￥1,280.00",
        ),
    )

    resp = _upload(client_admin, check_id, access)
    assert resp.status_code == 200, resp.text
    body = resp.json()
    assert body["ocr_status"] == "ok"
    assert body["invoice_no"] == "24312000000099887766"
    assert body["invoice_amount_cents"] == 128000


def test_upload_survives_ocr_failure(monkeypatch, client_admin, db):
    check_id, access = _make_check(client_admin, db)

    def boom(path):
        raise RuntimeError("model crashed")

    monkeypatch.setattr("app.routers.checks.recognize_invoice", boom)
    resp = _upload(client_admin, check_id, access)
    assert resp.status_code == 200
    body = resp.json()
    assert body["ocr_status"] == "failed"
    assert body["invoice_no"] is None

    thumb = client_admin.get(body["thumb_url"])
    assert thumb.status_code == 200


def test_evaluate_warns_on_buyer_mismatch_and_duplicate(monkeypatch, client_admin, db):
    fields = InvoiceFields(
        invoice_no="24312000000099887766",
        buyer_name="别的公司有限公司",
        amount_cents=100000,
    )
    monkeypatch.setattr(
        "app.routers.checks.recognize_invoice", lambda path: (fields, "stub")
    )

    check_a, access_a = _make_check(client_admin, db)
    assert _upload(client_admin, check_a, access_a).status_code == 200

    # 同一公司在另一张单据上用同一个发票号 → 查重提示
    check_b, access_b = _make_check(client_admin, db)
    assert _upload(client_admin, check_b, access_b).status_code == 200

    resp = client_admin.post(f"/api/checks/{check_b}/evaluate?access={access_b}")
    assert resp.status_code == 200, resp.text
    codes = {w["code"] for w in resp.json()["warnings"]}
    assert "invoice_buyer_mismatch" in codes
    assert "invoice_duplicate" in codes


def test_evaluate_warns_on_amount_mismatch(monkeypatch, client_admin, db):
    fields = InvoiceFields(invoice_no="24312000000099887700", amount_cents=50000)
    monkeypatch.setattr(
        "app.routers.checks.recognize_invoice", lambda path: (fields, "stub")
    )

    check_id, access = _make_check(client_admin, db)
    assert _upload(client_admin, check_id, access).status_code == 200

    resp = client_admin.post(f"/api/checks/{check_id}/evaluate?access={access}")
    body = resp.json()
    codes = {w["code"] for w in body["warnings"]}
    assert "invoice_amount_mismatch" in codes


def _make_check(client, db):
    """新建一张差旅单，返回 (check_id, access_token)。"""
    company = db.get(Company, client.company_id)
    token = company.portal_token
    created = client.post(
        f"/api/portal/{token}/checks",
        json={
            "employee_name": "张三",
            "dept": "市场部",
            "scene": "individual",
            "invoice_type": "digital",
            "amount_cents": 128000,
            "trip_days": 2,
            "hotel_nights": 2,
            "people": 1,
            "expense_type_codes": ["travel"],
        },
    )
    assert created.status_code == 200, created.text
    body = created.json()
    return body["check_id"], body["access_token"]


def test_upload_accepts_pdf(monkeypatch, client_admin, db):
    from io import BytesIO

    from PIL import Image

    buf = BytesIO()
    Image.new("RGB", (200, 100), "white").save(buf, "PDF")
    pdf_bytes = buf.getvalue()

    monkeypatch.setattr(
        "app.routers.checks.recognize_invoice",
        lambda path: (InvoiceFields(invoice_no="24312000000099887700"), "stub"),
    )
    check_id, access = _make_check(client_admin, db)
    resp = client_admin.post(
        f"/api/checks/{check_id}/attachments?access={access}",
        data={"attach_key": "hotel_invoice"},
        files={"file": ("invoice.pdf", BytesIO(pdf_bytes), "application/pdf")},
    )
    assert resp.status_code == 200, resp.text
    body = resp.json()
    assert body["ocr_status"] == "ok"
    assert body["invoice_no"] == "24312000000099887700"
    thumb = client_admin.get(body["thumb_url"])
    assert thumb.status_code == 200
    assert thumb.headers["content-type"].startswith("image/png")