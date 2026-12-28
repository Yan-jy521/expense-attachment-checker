import base64

PNG = base64.b64decode(
    "iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAYAAAAfFcSJAAAADUlEQVR42mP8z8BQDwAEhQGAhKmMIQAAAABJRU5ErkJggg=="
)


def _new_check(client, client_admin, nights: int = 2) -> tuple[int, str]:
    link = client_admin.get("/api/admin/portal-link").json()["url"]
    token = link.split("/p/")[1]
    created = client.post(
        f"/api/portal/{token}/checks",
        json={
            "employee_name": "璧靛叚",
            "dept": "閲囪喘",
            "amount_cents": 50000,
            "trip_days": nights,
            "hotel_nights": nights,
            "expense_type_codes": ["travel"],
        },
    ).json()
    return created["check_id"], created["access_token"]


def test_upload_attachment_with_form_field(client, client_admin):
    cid, access = _new_check(client, client_admin)

    r = client.post(
        f"/api/checks/{cid}/attachments?access={access}",
        data={"attach_key": "hotel_invoice"},
        files={"file": ("a.png", PNG, "image/png")},
    )
    assert r.status_code == 200, r.text
    body = r.json()
    assert body["thumb_url"].startswith(f"/api/checks/{cid}/attachments/")
    assert f"access={access}" in body["thumb_url"]

    thumb = client.get(body["thumb_url"])
    assert thumb.status_code == 200

    detail = client.get(f"/api/checks/{cid}?access={access}").json()
    assert len(detail["attachments"]) == 1
    assert detail["attachments"][0]["attach_key"] == "hotel_invoice"


def test_upload_attachment_requires_attach_key(client, client_admin):
    cid, access = _new_check(client, client_admin)
    r = client.post(
        f"/api/checks/{cid}/attachments?access={access}",
        files={"file": ("a.png", PNG, "image/png")},
    )
    assert r.status_code == 422


def test_upload_attachment_rejects_bad_type(client, client_admin):
    cid, access = _new_check(client, client_admin)
    r = client.post(
        f"/api/checks/{cid}/attachments?access={access}",
        data={"attach_key": "hotel_invoice"},
        files={"file": ("a.txt", b"hello", "text/plain")},
    )
    assert r.status_code == 400


def test_employee_can_open_original_file(client, client_admin):
    cid, access = _new_check(client, client_admin)
    up = client.post(
        f"/api/checks/{cid}/attachments?access={access}",
        data={"attach_key": "hotel_invoice"},
        files={"file": ("a.png", PNG, "image/png")},
    ).json()
    assert up["file_url"].startswith(f"/api/checks/{cid}/attachments/")

    r = client.get(up["file_url"])
    assert r.status_code == 200
    assert r.headers["content-type"].startswith("image/png")
    assert r.content == PNG

    denied = client.get(
        f"/api/checks/{cid}/attachments/{up['id']}/file?access=wrong"
    )
    assert denied.status_code == 404


def test_admin_can_list_and_open_attachments(client, client_admin):
    cid, access = _new_check(client, client_admin)
    up = client.post(
        f"/api/checks/{cid}/attachments?access={access}",
        data={"attach_key": "hotel_invoice"},
        files={"file": ("a.png", PNG, "image/png")},
    ).json()

    rows = client_admin.get(f"/api/admin/checks/{cid}/attachments")
    assert rows.status_code == 200
    data = rows.json()
    assert len(data) == 1
    assert data[0]["attach_name"] == "住宿发票"
    assert data[0]["file_url"] == f"/api/admin/checks/{cid}/attachments/{up['id']}/file"

    thumb = client_admin.get(data[0]["thumb_url"])
    assert thumb.status_code == 200

    original = client_admin.get(data[0]["file_url"])
    assert original.status_code == 200
    assert original.content == PNG

    listed = client_admin.get("/api/admin/checks").json()
    assert listed[0]["attachment_count"] == 1


