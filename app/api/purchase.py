from fastapi import APIRouter, HTTPException

from app.models.schemas import (
    PurchaseOrderRequest,
    PurchaseOrderResponse,
    PurchaseRecommendationResponse,
    PurchaseRequest,
)
from app.tools.purchase_tool import create_purchase_order, recommend_purchase

router = APIRouter(prefix="/api/purchase", tags=["purchase"])


@router.post("/recommend", response_model=PurchaseRecommendationResponse)
def purchase_recommend(payload: PurchaseRequest) -> PurchaseRecommendationResponse:
    try:
        return PurchaseRecommendationResponse(**recommend_purchase(payload.product_id))
    except KeyError as exc:
        raise HTTPException(status_code=404, detail="Product not found") from exc


@router.post("/orders", response_model=PurchaseOrderResponse)
def create_order(payload: PurchaseOrderRequest) -> PurchaseOrderResponse:
    try:
        order = create_purchase_order(payload.product_id, payload.count)
    except KeyError as exc:
        raise HTTPException(status_code=404, detail="Product not found") from exc
    return PurchaseOrderResponse(
        order_id=order.order_id,
        product_id=order.product_id,
        product_name=order.product_name,
        count=order.count,
        reason=order.reason,
        status=order.status.value,
        created_at=order.created_at,
    )
