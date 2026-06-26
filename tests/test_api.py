from fastapi.testclient import TestClient

from app.main import app


client_context = TestClient(app)
client = client_context.__enter__()


def teardown_module() -> None:
    client_context.__exit__(None, None, None)


def test_health() -> None:
    response = client.get("/api/health")
    assert response.status_code == 200
    assert response.json()["status"] == "ok"


def test_web_console() -> None:
    response = client.get("/")
    assert response.status_code == 200
    assert "仓储 AI 工作台" in response.text


def test_inventory_lookup() -> None:
    response = client.get("/api/inventory/1")
    assert response.status_code == 200
    payload = response.json()
    assert payload["product_name"] == "A商品"
    assert payload["quantity"] == 320


def test_purchase_recommendation() -> None:
    response = client.post("/api/purchase/recommend", json={"product_id": 2})
    assert response.status_code == 200
    payload = response.json()
    assert payload["recommend"] > 0
    assert payload["current_stock"] == 120


def test_inventory_inbound_and_outbound() -> None:
    inbound = client.post("/api/inventory/inbound", json={"product_id": 1, "count": 5})
    assert inbound.status_code == 200
    assert inbound.json()["product"]["quantity"] == 325

    outbound = client.post("/api/inventory/outbound", json={"product_id": 1, "count": 5})
    assert outbound.status_code == 200
    assert outbound.json()["product"]["quantity"] == 320


def test_inventory_outbound_rejects_insufficient_stock() -> None:
    response = client.post("/api/inventory/outbound", json={"product_id": 3, "count": 9999})
    assert response.status_code == 400
    assert "库存不足" in response.json()["detail"]


def test_inventory_adjustment() -> None:
    before_report = client.get("/api/report/daily").json()
    response = client.post("/api/inventory/adjust", json={"product_id": 5, "quantity": 101})
    assert response.status_code == 200
    payload = response.json()
    assert payload["product"]["quantity"] == 101
    assert payload["movement_type"] == "adjust"
    assert payload["changed"] == 6
    after_report = client.get("/api/report/daily").json()
    assert after_report["inbound"] == before_report["inbound"]
    assert after_report["outbound"] == before_report["outbound"]


def test_create_purchase_order() -> None:
    response = client.post("/api/purchase/orders", json={"product_id": 3, "count": 10})
    assert response.status_code == 200
    payload = response.json()
    assert payload["order_id"].startswith("PO-")
    assert payload["count"] == 10


def test_chat_routes_inventory_intent() -> None:
    response = client.post("/api/chat", json={"message": "A商品库存还有多少？"})
    assert response.status_code == 200
    payload = response.json()
    assert payload["intent"] == "inventory"
    assert "A商品" in payload["answer"]


def test_rag_chat() -> None:
    response = client.post("/api/rag/chat", json={"question": "危险品应该如何存放？"})
    assert response.status_code == 200
    payload = response.json()
    assert "危险品" in payload["answer"]
    assert payload["sources"]
