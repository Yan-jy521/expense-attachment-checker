def test_get_check_detail(client, client_admin):
    link = client_admin.get("/api/admin/portal-link").json()["url"]
    token = link.split("/p/")[1]
    cid = client.post(
        f"/api/portal/{token}/checks",
        json={
            "employee_name": "李娜",
            "dept": "行政",
            "amount_cents": 32000,
            "trip_days": 1,
            "hotel_nights": 1,
            "expense_type_codes": ["travel"],
        },
    ).json()
    access = cid["access_token"]
    cid = cid["check_id"]

    body = client.get(f"/api/checks/{cid}?access={access}").json()
    assert body["employee_name"] == "李娜"
    assert body["status"] == "draft"
    assert body["trip_days"] == 1 and body["hotel_nights"] == 1
    keys = {i["attach_key"] for i in body["items"]}
    assert {"travel_approval", "itinerary", "hotel_invoice"} <= keys
    hotel = next(i for i in body["items"] if i["attach_key"] == "hotel_invoice")
    assert hotel["expense_type_name"] == "差旅"
    assert hotel["depends_on"] == "nights"
    assert hotel["attach_name"] == "住宿发票"
    assert hotel["present_count"] == 0
    assert hotel["required"] == 1
    assert body["attachments"] == []


def test_required_count_follows_nights(client, client_admin):
    link = client_admin.get("/api/admin/portal-link").json()["url"]
    token = link.split("/p/")[1]
    cid = client.post(
        f"/api/portal/{token}/checks",
        json={
            "employee_name": "王五",
            "trip_days": 3,
            "hotel_nights": 3,
            "amount_cents": 90000,
            "expense_type_codes": ["travel"],
        },
    ).json()
    access = cid["access_token"]
    cid = cid["check_id"]

    body = client.get(f"/api/checks/{cid}?access={access}").json()
    hotel = next(i for i in body["items"] if i["attach_key"] == "hotel_invoice")
    receipt = next(i for i in body["items"] if i["attach_key"] == "hotel_receipt")
    approval = next(i for i in body["items"] if i["attach_key"] == "travel_approval")
    assert hotel["required"] == 3
    assert receipt["required"] == 3
    assert approval["required"] == 1


def test_get_check_detail_404(client):
    r = client.get("/api/checks/999999")
    assert r.status_code == 404


def test_thumb_missing_404(client):
    r = client.get("/api/checks/1/attachments/999999/thumb")
    assert r.status_code == 404
