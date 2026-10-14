import json
from pathlib import Path
from typing import Any, List, Optional

from .. import config
from ..models.homework import (
    HomeworkList,
    HomeworkItem,
    HomeworkCounters,
    HomeworkUploadResponse,
    HomeworkEvaluationResponse,
)

_HOMEWORK_MIME_TYPES = {
    ".docx": "application/vnd.openxmlformats-officedocument.wordprocessingml.document",
    ".zip": "application/zip",
    ".pdf": "application/pdf",
}


class HomeworkEndpoints:
    # Journal rejects answerText longer than 1024 characters.
    DIARY_ANSWER_TEXT_MAX_LEN = config.HOMEWORK_ANSWER_MAX_LEN

    def __init__(self, client: "TopAcademyClient"):
        self._client = client

    async def get_counters(self) -> HomeworkCounters:
        """
        GET /count/homework.
        Возвращает: список {counter_type: int, counter: int} — счётчики ДЗ.
        Пример: [{"counter_type": 1, "counter": 23}, {"counter_type": 0, "counter": 20}, ...]
        """
        data = await self._client._request("GET", "/count/homework")
        return HomeworkCounters.model_validate(data)

    async def get_group_history(self, group_id: Optional[int] = None) -> list:
        """
        GET /homework/settings/group-history.
        Опционально: group_id в query. Возвращает: история групп по домашним заданиям.
        """
        params = {"group_id": group_id} if group_id is not None else None
        data = await self._client._request(
            "GET",
            "/homework/settings/group-history",
            params=params,
        )
        return data if isinstance(data, list) else [data]

    async def get_evaluation_tags(self) -> list:
        """
        GET /homework/evaluation/operations/get-tags.
        Возвращает: список тегов для оценки ДЗ (структура из API).
        """
        data = await self._client._request("GET", "/homework/evaluation/operations/get-tags")
        return data if isinstance(data, list) else [data]

    async def get_info(self, id_: int) -> HomeworkItem:
        """GET /homework/evaluation/operations/get?id=... Возвращает: один элемент ДЗ (HomeworkItem)."""
        data = await self._client._request(
            "GET",
            "/homework/evaluation/operations/get",
            params={"id": id_},
        )
        return HomeworkItem.model_validate(data)

    async def has_material(self, id_: int) -> bool:
        """POST /homework/operations/has-material. Возвращает: есть ли материал по ДЗ (bool)."""
        data = await self._client._request(
            "POST",
            "/homework/operations/has-material",
            json_={"id": id_},
        )
        return bool(data)

    async def delete_homework(self, id_: int) -> Any:
        """POST /homework/operations/delete — удалить сдачу/черновик ДЗ."""
        return await self._client._request(
            "POST",
            "/homework/operations/delete",
            json_={"id": id_},
        )

    async def list_homeworks(
        self,
        page_start: int = 1,
        status: int = 0,
        type_: int = 0,
        group_id: Optional[int] = None,
    ) -> HomeworkList:
        """
        GET /homework/operations/list?page=&status=&type=&group_id=.
        Возвращает: список ДЗ (HomeworkList). Пагинация по page_size, до max_pages.
        """

        items: List[HomeworkItem] = []
        page_size = self._client.homework_page_size
        max_pages = self._client.homework_max_pages

        for page in range(page_start, max_pages + 1):
            params = {
                "page": page,
                "status": status,
                "type": type_,
                "group_id": group_id,
            }

            data = await self._client._request(
                "GET",
                "/homework/operations/list",
                params=params,
            )

            if not data:
                break

            page_items = [HomeworkItem.model_validate(i) for i in data]
            items.extend(page_items)

            if len(data) < page_size:
                break

        return HomeworkList(root=items)

    async def create_homework(
        self,
        id_: int,
        file_path: Optional[str] = None,
        answer_text: Optional[str] = None,
        spent_hours: str = "00",
        spent_minutes: str = "00",
    ) -> HomeworkUploadResponse:
        """
        POST /homework/operations/create (multipart: id, answerText, spentTimeHour, spentTimeMin, file).
        Возвращает: HomeworkUploadResponse (id, filename, file_path, mark, creation_time, stud_answer, auto_mark).
        """

        max_len = self._client.homework_answer_max_len
        clipped = (answer_text or "")[:max_len]
        data = {
            "id": str(id_),
            "answerText": clipped,
            "spentTimeHour": spent_hours,
            "spentTimeMin": spent_minutes,
        }

        file_handle = None
        try:
            files = None
            if file_path:
                file = Path(file_path)
                file_handle = file.open("rb")
                mime = _HOMEWORK_MIME_TYPES.get(file.suffix.lower(), "application/octet-stream")
                files = {
                    "file": (
                        file.name,
                        file_handle,
                        mime,
                    )
                }

            payload = await self._client._request(
                "POST",
                "/homework/operations/create",
                data=data,
                files=files,
            )
        finally:
            if file_handle is not None:
                file_handle.close()

        return HomeworkUploadResponse.model_validate(payload)

    async def rate_homework(
        self,
        id_dom_zad: int,
        mark: int,
        comment: str = "",
        tags: Optional[List[str]] = None,
    ) -> HomeworkEvaluationResponse:
        """
        POST /homework/evaluation/operations/save (EvaluationHomeworkForm JSON).
        Возвращает: HomeworkEvaluationResponse (id, id_dom_zad, id_stud, mark, comment, tags).
        """

        payload = {
            "EvaluationHomeworkForm": json.dumps({
                "id": None,
                "idDomZad": id_dom_zad,
                "idStud": None,
                "mark": mark,
                "comment": comment,
                "tags": tags or [],
            })
        }

        data = await self._client._request(
            "POST",
            "/homework/evaluation/operations/save",
            data=payload,
        )
        return HomeworkEvaluationResponse.model_validate(data)
