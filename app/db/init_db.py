from datetime import date, timedelta

from sqlalchemy import select
from sqlalchemy import text
from sqlalchemy.orm import Session

from app.db.session import Base, engine
from app.models.db_models import InventoryItemORM, StockMovementORM


def init_db() -> None:
    Base.metadata.create_all(bind=engine)
    with Session(engine) as session:
        ensure_lightweight_migrations(session)
        seed_db(session)


def ensure_lightweight_migrations(session: Session) -> None:
    if engine.dialect.name != "sqlite":
        return
    columns = {row[1] for row in session.execute(text("PRAGMA table_info(stock_movements)")).all()}
    if "note" not in columns:
        session.execute(text("ALTER TABLE stock_movements ADD COLUMN note VARCHAR(200)"))
        session.commit()


def seed_db(session: Session) -> None:
    exists = session.scalar(select(InventoryItemORM.product_id).limit(1))
    if exists is not None:
        return

    today = date.today()
    session.add_all(
        [
            InventoryItemORM(product_id=1, product_name="A商品", sku="SKU-A-001", quantity=320, safe_stock=200, location="A-01-02"),
            InventoryItemORM(product_id=2, product_name="B商品", sku="SKU-B-002", quantity=120, safe_stock=180, location="B-02-04"),
            InventoryItemORM(product_id=3, product_name="C商品", sku="SKU-C-003", quantity=48, safe_stock=80, location="C-03-01"),
            InventoryItemORM(product_id=4, product_name="安全手套", sku="SKU-PPE-101", quantity=560, safe_stock=300, location="PPE-01"),
            InventoryItemORM(product_id=5, product_name="危险品周转箱", sku="SKU-DG-008", quantity=95, safe_stock=100, location="DG-01"),
        ]
    )
    session.add_all(
        [
            StockMovementORM(product_id=1, movement_type="outbound", count=80, occurred_on=today),
            StockMovementORM(product_id=1, movement_type="inbound", count=120, occurred_on=today),
            StockMovementORM(product_id=2, movement_type="outbound", count=150, occurred_on=today),
            StockMovementORM(product_id=3, movement_type="outbound", count=70, occurred_on=today),
            StockMovementORM(product_id=4, movement_type="outbound", count=40, occurred_on=today),
            StockMovementORM(product_id=5, movement_type="outbound", count=45, occurred_on=today),
            StockMovementORM(product_id=1, movement_type="outbound", count=65, occurred_on=today - timedelta(days=1)),
            StockMovementORM(product_id=2, movement_type="outbound", count=135, occurred_on=today - timedelta(days=1)),
            StockMovementORM(product_id=3, movement_type="outbound", count=72, occurred_on=today - timedelta(days=1)),
            StockMovementORM(product_id=1, movement_type="outbound", count=92, occurred_on=today - timedelta(days=2)),
            StockMovementORM(product_id=2, movement_type="outbound", count=118, occurred_on=today - timedelta(days=2)),
            StockMovementORM(product_id=3, movement_type="outbound", count=64, occurred_on=today - timedelta(days=2)),
            StockMovementORM(product_id=4, movement_type="inbound", count=260, occurred_on=today - timedelta(days=2)),
        ]
    )
    session.commit()
