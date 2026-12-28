from app.models import Check


def test_full_flow(client_admin, client, db):
    # 1. 财务拿到员工自查链接
    link = client_admin.get("/api/admin/portal-link").json()["url"]
    token = link.split("/p/")[1]

    # 2. 员工打开链接，看到 8 类模板
    home = client.get(f"/api/portal/{token}")
    assert home.status_code == 200
    codes = [t["code"] for t in home.json()["expense_types"]]
    assert "travel" in codes and len(codes) == 8

    # 3. 员工建一张差旅单
    created = client.post(
        f"/api/portal/{token}/checks",
        json={
            "employee_name": "张伟",
            "dept": "销售",
            "invoice_type": "digital",
            "amount_cents": 128000,
            "trip_days": 2,
            "hotel_nights": 2,
            "people": 1,
            "expense_type_codes": ["travel"],
        },
    )
    assert created.status_code == 200
    check_id = created.json()["check_id"]
    access = created.json()["access_token"]

    # 4. 首次评估：缺住宿发票等
    first = client.post(f"/api/checks/{check_id}/evaluate?access={access}").json()
    assert first["status"] == "draft"
    assert any(m["attach_key"] == "hotel_invoice" for m in first["missing"])

    # 5. 员工逐项勾选后复评，全部满足 → 出票
    rules = client_admin.get("/api/admin/expense-types").json()
    travel = next(t for t in rules if t["code"] == "travel")
    present = {
        "travel_approval": 1,
        "itinerary": 1,
        "hotel_invoice": 2,
        "hotel_receipt": 2,
        "transport_ticket": 1,
    }
    items = [
        {"expense_type_id": travel["id"], "attach_key": k, "present_count": v}
        for k, v in present.items()
    ]
    saved = client.post(
        f"/api/checks/{check_id}/items?access={access}", json={"items": items}
    )
    assert saved.status_code == 200
    final = client.post(f"/api/checks/{check_id}/evaluate?access={access}").json()
    assert final["status"] == "passed"
    assert final["ticket_no"].startswith("T-")

    # 6. 凭条核验：快照含已核项
    ticket = client.get(f"/api/tickets/{final['ticket_no']}").json()
    assert ticket["employee"] == "张伟"
    assert any(i["attach_key"] == "hotel_invoice" and i["present_count"] == 2 for i in ticket["items"])

    # 7. 财务记录里能看到这张单，并可标记退回
    rows = client_admin.get("/api/admin/checks").json()
    row = next(r for r in rows if r["id"] == check_id)
    assert row["status"] == "passed"
    r = client_admin.post(
        f"/api/admin/checks/{check_id}/review",
        json={"review_status": "approved", "reason": ""},
    )
    assert r.status_code == 200
    db.expire_all()
    assert db.get(Check, check_id).review_status == "approved"


def test_check_endpoints_require_access_token(client_admin, client):
    link = client_admin.get("/api/admin/portal-link").json()["url"]
    token = link.split("/p/")[1]
    created = client.post(
        f"/api/portal/{token}/checks",
        json={
            "employee_name": "赵六",
            "amount_cents": 10000,
            "trip_days": 1,
            "hotel_nights": 1,
            "expense_type_codes": ["travel"],
        },
    ).json()
    cid, access = created["check_id"], created["access_token"]

    assert client.get(f"/api/checks/{cid}").status_code == 404
    assert client.get(f"/api/checks/{cid}?access=bogus").status_code == 404
    assert client.get(f"/api/checks/{cid}?access={access}").status_code == 200
    assert client.post(f"/api/checks/{cid}/items", json={"items": []}).status_code == 404
    assert client.post(f"/api/checks/{cid}/evaluate").status_code == 404
    assert client.post(f"/api/checks/{cid}/issue").status_code == 404
