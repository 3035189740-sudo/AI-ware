from datetime import datetime
from typing import Any

from pydantic import BaseModel, Field


class ChatRequest(BaseModel):
    message: str = Field(..., min_length=1, examples=["A商品库存还有多少？"])


class ChatResponse(BaseModel):
    answer: str
    intent: str
    data: dict[str, Any] | None = None


class InventoryResponse(BaseModel):
    product_id: int
    product_name: str
    sku: str
    quantity: int
    safe_stock: int
    unit: str
    location: str
    status: str


class InventoryListResponse(BaseModel):
    items: list[InventoryResponse]


class WarningResponse(BaseModel):
    warnings: list[InventoryResponse]
    count: int


class StockMovementRequest(BaseModel):
    product_id: int = Field(..., ge=1)
    count: int = Field(..., ge=1)
    note: str | None = Field(default=None, max_length=200)


class StockAdjustmentRequest(BaseModel):
    product_id: int = Field(..., ge=1)
    quantity: int = Field(..., ge=0)
    note: str | None = Field(default=None, max_length=200)


class StockMovementResponse(BaseModel):
    product: InventoryResponse
    movement_type: str
    count: int
    changed: int | None = None
    message: str


class PurchaseRequest(BaseModel):
    product_id: int = Field(..., ge=1)


class PurchaseRecommendationResponse(BaseModel):
    product_id: int
    product_name: str
    current_stock: int
    safe_stock: int
    predict_sales: int
    recommend: int
    reason: str


class PurchaseOrderRequest(BaseModel):
    product_id: int = Field(..., ge=1)
    count: int | None = Field(default=None, ge=1)


class PurchaseOrderResponse(BaseModel):
    order_id: str
    product_id: int
    product_name: str
    count: int
    reason: str
    status: str
    created_at: datetime


class RagChatRequest(BaseModel):
    question: str = Field(..., min_length=1, examples=["危险品应该如何存放？"])


class RagChatResponse(BaseModel):
    answer: str
    sources: list[str]


class UploadResponse(BaseModel):
    status: str
    chunks: int


class DailyReportResponse(BaseModel):
    inbound: int
    outbound: int
    warning: int
    turnover_rate: float
    slow_moving: list[str]
    purchase_suggestions: list[PurchaseRecommendationResponse]
