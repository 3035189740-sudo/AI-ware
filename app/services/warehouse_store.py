from __future__ import annotations

from datetime import date, timedelta
from statistics import mean
from uuid import uuid4

from sqlalchemy import func, select, update
from sqlalchemy.orm import Session

from app.db.session import SessionLocal
from app.models.db_models import InventoryItemORM, PurchaseOrderORM, StockMovementORM
from app.models.entities import InventoryItem, PurchaseOrder, PurchaseStatus


class WarehouseStore:
    """Database-backed warehouse store.

    The service opens short-lived sessions for simple script/tool use. FastAPI
    endpoints can still call it directly while the API surface remains compact.
    """

    def list_inventory(self) -> list[InventoryItem]:
        with SessionLocal() as session:
            rows = session.scalars(select(InventoryItemORM).order_by(InventoryItemORM.product_id)).all()
            return [self._to_entity(row) for row in rows]

    def get_inventory(self, product_id: int) -> InventoryItem | None:
        with SessionLocal() as session:
            row = session.get(InventoryItemORM, product_id)
            return self._to_entity(row) if row else None

    def find_inventory_by_name(self, text: str) -> InventoryItem | None:
        normalized = text.lower()
        with SessionLocal() as session:
            rows = session.scalars(select(InventoryItemORM)).all()
            for row in rows:
                if row.product_name.lower() in normalized or row.sku.lower() in normalized:
                    return self._to_entity(row)
        return None

    def low_stock_items(self) -> list[InventoryItem]:
        with SessionLocal() as session:
            rows = session.scalars(
                select(InventoryItemORM)
                .where(InventoryItemORM.quantity < InventoryItemORM.safe_stock)
                .order_by(InventoryItemORM.product_id)
            ).all()
            return [self._to_entity(row) for row in rows]

    def inbound_stock(self, product_id: int, count: int, note: str | None = None) -> InventoryItem:
        with SessionLocal() as session:
            item = self._get_item_or_raise(session, product_id)
            item.quantity += count
            self._record_movement(session, product_id, "inbound", count, note)
            session.commit()
            session.refresh(item)
            return self._to_entity(item)

    def outbound_stock(self, product_id: int, count: int, note: str | None = None) -> InventoryItem:
        with SessionLocal() as session:
            item = self._get_item_or_raise(session, product_id)
            result = session.execute(
                update(InventoryItemORM)
                .where(
                    InventoryItemORM.product_id == product_id,
                    InventoryItemORM.quantity >= count,
                )
                .values(quantity=InventoryItemORM.quantity - count)
            )
            if result.rowcount != 1:
                session.rollback()
                raise ValueError(f"{item.product_name} 当前库存不足，无法出库 {count}{item.unit}")
            self._record_movement(session, product_id, "outbound", count, note)
            session.commit()
            updated_item = self._get_item_or_raise(session, product_id)
            return self._to_entity(updated_item)

    def adjust_stock(self, product_id: int, quantity: int, note: str | None = None) -> InventoryItem:
        with SessionLocal() as session:
            item = self._get_item_or_raise(session, product_id)
            delta = quantity - item.quantity
            item.quantity = quantity
            if delta != 0:
                self._record_movement(session, product_id, "adjust", abs(delta), note)
            session.commit()
            session.refresh(item)
            return self._to_entity(item)

    def recent_sales_prediction(self, product_id: int, days: int = 3) -> int:
        with SessionLocal() as session:
            return self._recent_sales_prediction(session, product_id, days)

    def recommend_purchase(self, product_id: int) -> dict:
        with SessionLocal() as session:
            item = session.get(InventoryItemORM, product_id)
            if item is None:
                raise KeyError(f"Product {product_id} not found")
            return self._recommend_purchase(session, item)

    def create_purchase_order(self, product_id: int, count: int | None = None) -> PurchaseOrder:
        with SessionLocal() as session:
            item = session.get(InventoryItemORM, product_id)
            if item is None:
                raise KeyError(f"Product {product_id} not found")
            recommendation = self._recommend_purchase(session, item)
            if count is None:
                count = recommendation["recommend"]
            if count <= 0:
                count = max(1, recommendation["safe_stock"] - recommendation["current_stock"])

            order = PurchaseOrderORM(
                order_id=f"PO-{uuid4().hex[:10].upper()}",
                product_id=product_id,
                product_name=recommendation["product_name"],
                count=count,
                reason=recommendation["reason"],
                status=PurchaseStatus.DRAFT.value,
            )
            session.add(order)
            session.commit()
            session.refresh(order)
            return PurchaseOrder(
                order_id=order.order_id,
                product_id=order.product_id,
                product_name=order.product_name,
                count=order.count,
                reason=order.reason,
                status=PurchaseStatus(order.status),
                created_at=order.created_at,
            )

    def daily_report(self) -> dict:
        today = date.today()
        with SessionLocal() as session:
            inbound = self._sum_movement(session, "inbound", today)
            outbound = self._sum_movement(session, "outbound", today)
            total_stock = session.scalar(select(func.sum(InventoryItemORM.quantity))) or 0
            turnover_rate = round(outbound / total_stock, 4) if total_stock else 0.0
            items = session.scalars(select(InventoryItemORM).order_by(InventoryItemORM.product_id)).all()
            warning_items = [item for item in items if item.quantity < item.safe_stock]
            slow_moving = [
                item.product_name
                for item in items
                if self._recent_sales_prediction(session, item.product_id) == 0
            ]
            suggestions = [self.recommend_purchase(item.product_id) for item in warning_items]
            return {
                "inbound": inbound,
                "outbound": outbound,
                "warning": len(warning_items),
                "turnover_rate": turnover_rate,
                "slow_moving": slow_moving,
                "purchase_suggestions": suggestions,
            }

    def _recent_sales_prediction(self, session: Session, product_id: int, days: int = 3) -> int:
        today = date.today()
        start = today - timedelta(days=days - 1)
        counts = session.scalars(
            select(StockMovementORM.count).where(
                StockMovementORM.product_id == product_id,
                StockMovementORM.movement_type == "outbound",
                StockMovementORM.occurred_on >= start,
                StockMovementORM.occurred_on <= today,
            )
        ).all()
        if not counts:
            return 0
        return round(mean(counts) * 3)

    def _recommend_purchase(self, session: Session, item: InventoryItemORM) -> dict:
        predict_sales = self._recent_sales_prediction(session, item.product_id)
        target_stock = max(item.safe_stock + predict_sales, item.safe_stock * 2)
        recommend = max(0, target_stock - item.quantity)
        reason = (
            f"{item.product_name} 当前库存 {item.quantity}{item.unit}，"
            f"安全库存 {item.safe_stock}{item.unit}，近三日预测需求 {predict_sales}{item.unit}。"
        )
        if recommend > 0:
            reason += f"建议补货 {recommend}{item.unit}。"
        else:
            reason += "当前无需补货。"
        return {
            "product_id": item.product_id,
            "product_name": item.product_name,
            "current_stock": item.quantity,
            "safe_stock": item.safe_stock,
            "predict_sales": predict_sales,
            "recommend": recommend,
            "reason": reason,
        }

    def _sum_movement(self, session: Session, movement_type: str, occurred_on: date) -> int:
        return session.scalar(
            select(func.sum(StockMovementORM.count)).where(
                StockMovementORM.movement_type == movement_type,
                StockMovementORM.occurred_on == occurred_on,
            )
        ) or 0

    def _get_item_or_raise(self, session: Session, product_id: int) -> InventoryItemORM:
        item = session.get(InventoryItemORM, product_id)
        if item is None:
            raise KeyError(f"Product {product_id} not found")
        return item

    def _record_movement(
        self,
        session: Session,
        product_id: int,
        movement_type: str,
        count: int,
        note: str | None = None,
    ) -> None:
        session.add(
            StockMovementORM(
                product_id=product_id,
                movement_type=movement_type,
                count=count,
                occurred_on=date.today(),
                note=note,
            )
        )

    def _to_entity(self, row: InventoryItemORM) -> InventoryItem:
        return InventoryItem(
            product_id=row.product_id,
            product_name=row.product_name,
            sku=row.sku,
            quantity=row.quantity,
            safe_stock=row.safe_stock,
            unit=row.unit,
            location=row.location,
        )


warehouse_store = WarehouseStore()
