from __future__ import annotations

from datetime import date, datetime
from typing import Any, Optional

from ..models.schedule import ScheduleDay, ScheduleMonth
from ..utils import normalize_date


class ScheduleEndpoints:
    def __init__(self, client: "TopAcademyClient"):
        self._client = client

    async def get_schedule_month(self, date: str | datetime | date) -> ScheduleMonth:
        data = await self._client._request(
            "GET",
            "/schedule/operations/get-month",
            params={"date_filter": normalize_date(date)},
        )
        return ScheduleMonth.model_validate(data)

    async def get_schedule_day(self, date: str | datetime | date) -> ScheduleDay:
        data = await self._client._request(
            "GET",
            "/schedule/operations/get-by-date",
            params={"date_filter": normalize_date(date)},
        )
        return ScheduleDay.model_validate(data)

    async def get_by_date_range(
        self,
        date_start: str | datetime | date,
        date_end: str | datetime | date,
        *,
        extra_params: Optional[dict[str, Any]] = None,
    ) -> Any:
        """GET /schedule/operations/get-by-date-range."""
        params = {
            "date_start": normalize_date(date_start),
            "date_end": normalize_date(date_end),
        }
        if extra_params:
            params.update(extra_params)
        return await self._client._request(
            "GET", "/schedule/operations/get-by-date-range", params=params
        )

    async def get_month_events(self, date: str | datetime | date) -> Any:
        """GET /schedule/operations/month-events?date_filter=..."""
        return await self._client._request(
            "GET",
            "/schedule/operations/month-events",
            params={"date_filter": normalize_date(date)},
        )
