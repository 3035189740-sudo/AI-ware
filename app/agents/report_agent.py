from app.services.warehouse_store import warehouse_store


class ReportAgent:
    name = "report"

    def daily(self) -> dict:
        return warehouse_store.daily_report()
