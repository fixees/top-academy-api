"""Тесты user / schedule / metrics / rating / count."""

import httpx
import pytest
import respx

from tests.sample_data import (
    ATTENDANCE,
    AVG_GRADES,
    HOMEWORK_COUNTERS,
    LEADER_POINTS,
    RATING_ENTRY,
    SCHEDULE_ITEM,
    USER_INFO_OK,
)


@pytest.mark.asyncio
async def test_user_get_info(authed_client, respx_mock):
    respx_mock.get("/settings/user-info").respond(200, json=USER_INFO_OK)
    user = await authed_client.user.get_info()
    assert user.full_name == "Иван Иванов"
    assert user.current_group_id == 2


@pytest.mark.asyncio
async def test_schedule_month_and_day(authed_client, respx_mock):
    month_route = respx_mock.get("/schedule/operations/get-month").respond(
        200, json=[SCHEDULE_ITEM]
    )
    day_route = respx_mock.get("/schedule/operations/get-by-date").respond(
        200, json=[SCHEDULE_ITEM]
    )

    month = await authed_client.schedule.get_schedule_month("2026-03-14")
    day = await authed_client.schedule.get_schedule_day("2026-03-14")

    assert len(month) == 1
    assert day[0].room_name == "301"
    assert "date_filter=2026-03-14" in str(month_route.calls.last.request.url)
    assert "date_filter=2026-03-14" in str(day_route.calls.last.request.url)


@pytest.mark.asyncio
async def test_metrics_typed_and_raw(authed_client, respx_mock):
    respx_mock.get("/dashboard/info/future-exams").respond(200, json=["exam1"])
    respx_mock.get("/dashboard/progress/activity").respond(200, json=[{"a": 1}])
    respx_mock.get("/dashboard/chart/progress").respond(200, json=ATTENDANCE)
    respx_mock.get("/dashboard/chart/attendance").respond(200, json=ATTENDANCE)
    respx_mock.get("/dashboard/chart/average-progress").respond(200, json=AVG_GRADES)

    assert await authed_client.metrics.get_future_exams() == ["exam1"]
    assert await authed_client.metrics.get_activity() == [{"a": 1}]
    progress = await authed_client.metrics.get_progress_chart()
    assert progress[0]["date"] == "2026-01"
    att = await authed_client.metrics.get_attendance()
    avg = await authed_client.metrics.get_average_grade()
    assert att[0].points == 90
    assert avg[0].points == 4


@pytest.mark.asyncio
async def test_rating_endpoints(authed_client, respx_mock):
    respx_mock.get("/dashboard/progress/leader-stream-points").respond(
        200, json=LEADER_POINTS
    )
    respx_mock.get("/dashboard/progress/leader-group-points").respond(
        200, json=LEADER_POINTS
    )
    respx_mock.get("/dashboard/progress/leader-stream").respond(
        200, json=[RATING_ENTRY]
    )
    respx_mock.get("/dashboard/progress/leader-group").respond(
        200, json=[RATING_ENTRY]
    )

    sp = await authed_client.rating.get_leader_stream_points()
    gp = await authed_client.rating.get_leader_group_points()
    stream = await authed_client.rating.get_leader_stream()
    group = await authed_client.rating.get_group_leaders()

    assert sp.studentPosition == 16
    assert gp.monthDiff == 1
    assert stream[0].amount == 100
    assert group[0].full_name == "Иван"


@pytest.mark.asyncio
async def test_count_endpoints(authed_client, respx_mock):
    page_route = respx_mock.get("/count/page-counters").respond(
        200, json=HOMEWORK_COUNTERS
    )
    respx_mock.get("/count/library").respond(200, json={"count": 5})
    respx_mock.get("/count/homework").respond(200, json=HOMEWORK_COUNTERS)

    pages = await authed_client.count.get_page_counters(filter_type=1)
    assert pages[0]["counter_type"] == 0
    assert "filter_type=1" in str(page_route.calls.last.request.url)

    lib = await authed_client.count.get_library_count()
    assert lib == {"count": 5}

    hw = await authed_client.count.get_homework_count()
    assert len(hw) == 2


@pytest.mark.asyncio
async def test_list_homeworks_caps_at_page_10(authed_client, respx_mock):
    """Пагинация обходит страницы 1..10 включительно при полных страницах."""
    full = [
        {
            **{
                "id": i,
                "id_spec": 1,
                "id_teach": 1,
                "id_group": 1,
                "fio_teach": "T",
                "theme": f"t{i}",
                "completion_time": "2026-01-01",
                "creation_time": "2026-01-01",
                "overdue_time": None,
                "filename": None,
                "file_path": None,
                "comment": None,
                "name_spec": "S",
                "status": 0,
                "common_status": None,
                "homework_stud": None,
                "homework_comment": None,
                "cover_image": None,
            }
        }
        for i in range(10)
    ]

    def handler(request):
        return httpx.Response(200, json=full)

    route = respx_mock.get("/homework/operations/list").mock(side_effect=handler)
    result = await authed_client.homework.list_homeworks(page_start=1)
    assert route.call_count == 10  # pages 1..10
    assert len(result) == 100
