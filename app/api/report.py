from fastapi import APIRouter

from app.agents.report_agent import ReportAgent
from app.models.schemas import DailyReportResponse

router = APIRouter(prefix="/api/report", tags=["report"])
report_agent = ReportAgent()


@router.get("/daily", response_model=DailyReportResponse)
def daily_report() -> DailyReportResponse:
    return DailyReportResponse(**report_agent.daily())
