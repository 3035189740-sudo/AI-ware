from dataclasses import dataclass, field
from datetime import UTC, date, datetime
from enum import StrEnum
from uuid import uuid4


class PurchaseStatus(StrEnum):
    DRAFT = "draft"
    SUBMITTED = "submitted"


@dataclass
class InventoryItem:
    product_id: int
    product_name: str
    sku: str
    quantity: int
    safe_stock: int
    unit: str = "件"
    location: str = "A区"

    @property
    def status(self) -> str:
        if self.quantity < self.safe_stock:
            return "warning"
        if self.quantity <= int(self.safe_stock * 1.1):
            return "attention"
        return "normal"


@dataclass
class StockMovement:
    product_id: int
    movement_type: str
    count: int
    occurred_on: date


@dataclass
class PurchaseOrder:
    product_id: int
    product_name: str
    count: int
    reason: str
    status: PurchaseStatus = PurchaseStatus.DRAFT
    order_id: str = field(default_factory=lambda: f"PO-{uuid4().hex[:10].upper()}")
    created_at: datetime = field(default_factory=lambda: datetime.now(UTC))
