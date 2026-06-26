from fastapi import APIRouter, HTTPException

from app.models.schemas import (
    InventoryListResponse,
    InventoryResponse,
    StockAdjustmentRequest,
    StockMovementRequest,
    StockMovementResponse,
    WarningResponse,
)
from app.services.warehouse_store import warehouse_store

router = APIRouter(prefix="/api/inventory", tags=["inventory"])


def to_inventory_response(item) -> InventoryResponse:
    return InventoryResponse(
        product_id=item.product_id,
        product_name=item.product_name,
        sku=item.sku,
        quantity=item.quantity,
        safe_stock=item.safe_stock,
        unit=item.unit,
        location=item.location,
        status=item.status,
    )


@router.get("", response_model=InventoryListResponse)
def list_inventory() -> InventoryListResponse:
    return InventoryListResponse(items=[to_inventory_response(item) for item in warehouse_store.list_inventory()])


@router.get("/warnings", response_model=WarningResponse)
def inventory_warnings() -> WarningResponse:
    warnings = [to_inventory_response(item) for item in warehouse_store.low_stock_items()]
    return WarningResponse(warnings=warnings, count=len(warnings))


@router.post("/inbound", response_model=StockMovementResponse)
def inbound_stock(payload: StockMovementRequest) -> StockMovementResponse:
    try:
        item = warehouse_store.inbound_stock(payload.product_id, payload.count, payload.note)
    except KeyError as exc:
        raise HTTPException(status_code=404, detail="Product not found") from exc
    return StockMovementResponse(
        product=to_inventory_response(item),
        movement_type="inbound",
        count=payload.count,
        message=f"{item.product_name} 入库 {payload.count}{item.unit}，当前库存 {item.quantity}{item.unit}。",
    )


@router.post("/outbound", response_model=StockMovementResponse)
def outbound_stock(payload: StockMovementRequest) -> StockMovementResponse:
    try:
        item = warehouse_store.outbound_stock(payload.product_id, payload.count, payload.note)
    except KeyError as exc:
        raise HTTPException(status_code=404, detail="Product not found") from exc
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc
    return StockMovementResponse(
        product=to_inventory_response(item),
        movement_type="outbound",
        count=payload.count,
        message=f"{item.product_name} 出库 {payload.count}{item.unit}，当前库存 {item.quantity}{item.unit}。",
    )


@router.post("/adjust", response_model=StockMovementResponse)
def adjust_stock(payload: StockAdjustmentRequest) -> StockMovementResponse:
    before = warehouse_store.get_inventory(payload.product_id)
    try:
        item = warehouse_store.adjust_stock(payload.product_id, payload.quantity, payload.note)
    except KeyError as exc:
        raise HTTPException(status_code=404, detail="Product not found") from exc
    changed = abs(payload.quantity - before.quantity) if before else None
    return StockMovementResponse(
        product=to_inventory_response(item),
        movement_type="adjust",
        count=payload.quantity,
        changed=changed,
        message=f"{item.product_name} 已调整为 {item.quantity}{item.unit}。",
    )


@router.get("/{product_id}", response_model=InventoryResponse)
def get_inventory(product_id: int) -> InventoryResponse:
    item = warehouse_store.get_inventory(product_id)
    if item is None:
        raise HTTPException(status_code=404, detail="Product not found")
    return to_inventory_response(item)
