"""Валидация pydantic-моделей."""

import pytest
from pydantic import ValidationError

from top_academy_api.models.auth import AuthLogin, CityData
from top_academy_api.models.dashboard import LeaderPointsResponse
from top_academy_api.models.homework import (
    HomeworkCounters,
    HomeworkItem,
    HomeworkList,
    HomeworkUploadResponse,
)
from top_academy_api.models.metrics import AttendanceMetrics, AverageGradesMetrics
from top_academy_api.models.rating import GroupRating, StreamRating
from top_academy_api.models.schedule import ScheduleDay, ScheduleItem, ScheduleMonth
from top_academy_api.models.user import UserInfo

from tests.sample_data import (
    ATTENDANCE,
    AUTH_LOGIN_OK,
    AVG_GRADES,
    HOMEWORK_COUNTERS,
    LEADER_POINTS,
    RATING_ENTRY,
    SCHEDULE_ITEM,
    UPLOAD_OK,
    USER_INFO_OK,
    homework_item,
)


def test_auth_login_parses_and_ignores_extra():
    model = AuthLogin.model_validate(AUTH_LOGIN_OK)
    assert model.access_token == "access-token-abc"
    assert model.city_data.id_city == 1
    assert model.city_data.name == "Москва"


def test_city_data_requires_fields():
    with pytest.raises(ValidationError):
        CityData.model_validate({"id_city": 1})


def test_user_info_gaming_points_alias():
    user = UserInfo.model_validate(USER_INFO_OK)
    assert user.full_name == "Иван Иванов"
    assert user.groups[0].status == 1
    assert user.gaming_points[0].type_id == 1
    assert user.gaming_points[0].points == 10


def test_homework_list_root_helpers():
    items = [homework_item(id_=1), homework_item(id_=2, theme="B")]
    lst = HomeworkList.model_validate(items)
    assert len(lst) == 2
    assert lst[0].id == 1
    assert list(lst)[1].theme == "B"
    assert "Тема" in str(lst) or "B" in str(lst)


def test_homework_item_optional_nulls():
    item = HomeworkItem.model_validate(homework_item())
    assert item.homework_stud is None
    assert item.overdue_time is None


def test_homework_counters():
    counters = HomeworkCounters.model_validate(HOMEWORK_COUNTERS)
    assert len(counters) == 2
    assert counters[0].counter_type == 0


def test_upload_response():
    up = HomeworkUploadResponse.model_validate(UPLOAD_OK)
    assert up.auto_mark is False
    assert up.id == 555


def test_schedule_models():
    day = ScheduleDay.model_validate([SCHEDULE_ITEM])
    month = ScheduleMonth.model_validate([SCHEDULE_ITEM])
    assert len(day) == 1
    assert isinstance(day[0], ScheduleItem)
    assert month[0].subject_name == "Python"


def test_metrics_models():
    att = AttendanceMetrics.model_validate(ATTENDANCE)
    avg = AverageGradesMetrics.model_validate(AVG_GRADES)
    assert att[0].has_rasp is True
    assert avg[0].points == 4


def test_leader_points_null_total():
    points = LeaderPointsResponse.model_validate(LEADER_POINTS)
    assert points.totalCount is None
    assert points.studentPosition == 16


def test_rating_root_models():
    group = GroupRating.model_validate([RATING_ENTRY])
    stream = StreamRating.model_validate([RATING_ENTRY])
    assert group[0].position == 1
    assert len(stream) == 1
