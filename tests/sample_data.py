"""Канонические JSON-фикстуры, близкие к ответам msapi."""

from __future__ import annotations

AUTH_LOGIN_OK = {
    "access_token": "access-token-abc",
    "refresh_token": "refresh-token-xyz",
    "expires_in_refresh": 1770993859,
    "expires_in_access": 1770890000,
    "city_data": {"id_city": 1, "name": "Москва", "prefix": "msk"},
    "user_type": 1,
}

USER_INFO_OK = {
    "groups": [
        {
            "name": "П-101",
            "id": 2,
            "group_status": 1,
            "is_primary": True,
        }
    ],
    "current_group_id": 2,
    "photo": "https://example.com/p.jpg",
    "full_name": "Иван Иванов",
    "age": 20,
    "group_name": "П-101",
    "stream_name": "Python",
    "birthday": "2005-01-15",
    "gaming_points": [
        {"new_gaming_point_types__id": 1, "points": 10},
    ],
}


def homework_item(
    *,
    id_: int = 101,
    theme: str = "Тема ДЗ",
    status: int = 0,
) -> dict:
    return {
        "id": id_,
        "id_spec": 5,
        "id_teach": 7,
        "id_group": 2,
        "fio_teach": "Петров П.П.",
        "theme": theme,
        "completion_time": "2026-03-20 23:59:00",
        "creation_time": "2026-03-10 12:00:00",
        "overdue_time": None,
        "filename": "task.pdf",
        "file_path": "https://example.com/task.pdf",
        "comment": "Сделать по образцу",
        "name_spec": "Python",
        "status": status,
        "common_status": 0,
        "homework_stud": None,
        "homework_comment": None,
        "cover_image": None,
    }


HOMEWORK_COUNTERS = [
    {"counter_type": 0, "counter": 3},
    {"counter_type": 1, "counter": 10},
]

SCHEDULE_ITEM = {
    "date": "2026-03-14",
    "lesson": 1,
    "started_at": "09:00",
    "finished_at": "10:30",
    "teacher_name": "Сидоров",
    "subject_name": "Python",
    "room_name": "301",
}

ATTENDANCE = [
    {"date": "2026-01", "points": 90, "previous_points": 80, "has_rasp": True},
]

AVG_GRADES = [
    {"date": "2026-01", "points": 4, "previous_points": 3, "has_rasp": True},
]

LEADER_POINTS = {
    "totalCount": None,
    "studentPosition": 16,
    "weekDiff": 0,
    "monthDiff": 1,
}

RATING_ENTRY = {
    "id": 1,
    "full_name": "Иван",
    "photo_path": None,
    "position": 1,
    "amount": 100,
}

UPLOAD_OK = {
    "id": 555,
    "filename": "solution.docx",
    "file_path": "/files/solution.docx",
    "tmp_file": None,
    "mark": None,
    "creation_time": "2026-03-14 15:00:00",
    "stud_answer": "ответ",
    "auto_mark": False,
}

EVAL_OK = {
    "id": 1,
    "id_dom_zad": 101,
    "id_stud": 9,
    "mark": 5,
    "comment": "ok",
    "tags": ["good"],
}
