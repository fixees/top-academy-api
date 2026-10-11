"""Тесты HomeworkEndpoints."""

from pathlib import Path

import httpx
import pytest
import respx

from tests.sample_data import (
    EVAL_OK,
    HOMEWORK_COUNTERS,
    UPLOAD_OK,
    homework_item,
)


@pytest.mark.asyncio
async def test_get_counters(authed_client, respx_mock):
    respx_mock.get("/count/homework").respond(200, json=HOMEWORK_COUNTERS)
    counters = await authed_client.homework.get_counters()
    assert len(counters) == 2
    assert counters[1].counter == 10


@pytest.mark.asyncio
async def test_get_group_history_with_and_without_group(authed_client, respx_mock):
    route = respx_mock.get("/homework/settings/group-history").respond(
        200, json=[{"id": 1}]
    )
    data = await authed_client.homework.get_group_history()
    assert data == [{"id": 1}]
    assert "group_id" not in str(route.calls.last.request.url)

    route2 = respx_mock.get("/homework/settings/group-history").respond(
        200, json={"id": 2}
    )
    data2 = await authed_client.homework.get_group_history(group_id=5)
    assert data2 == [{"id": 2}]
    assert "group_id=5" in str(route2.calls.last.request.url)


@pytest.mark.asyncio
async def test_get_evaluation_tags(authed_client, respx_mock):
    respx_mock.get("/homework/evaluation/operations/get-tags").respond(
        200, json=["tag1", "tag2"]
    )
    tags = await authed_client.homework.get_evaluation_tags()
    assert tags == ["tag1", "tag2"]


@pytest.mark.asyncio
async def test_get_info(authed_client, respx_mock):
    item = homework_item(id_=42)
    route = respx_mock.get("/homework/evaluation/operations/get").respond(200, json=item)
    hw = await authed_client.homework.get_info(42)
    assert hw.id == 42
    assert "id=42" in str(route.calls.last.request.url)


@pytest.mark.asyncio
async def test_has_material_truthy_dict(authed_client, respx_mock):
    # Текущее поведение: bool({"ok": True}) == True
    respx_mock.post("/homework/operations/has-material").respond(
        200, json={"has": True}
    )
    assert await authed_client.homework.has_material(1) is True


@pytest.mark.asyncio
async def test_has_material_false_empty(authed_client, respx_mock):
    respx_mock.post("/homework/operations/has-material").respond(200, json=[])
    assert await authed_client.homework.has_material(1) is False


@pytest.mark.asyncio
async def test_list_homeworks_single_page(authed_client, respx_mock):
    page = [homework_item(id_=i) for i in range(3)]
    route = respx_mock.get("/homework/operations/list").respond(200, json=page)

    result = await authed_client.homework.list_homeworks(group_id=2, status=4)
    assert len(result) == 3
    assert route.call_count == 1
    assert "status=4" in str(route.calls.last.request.url)
    assert "group_id=2" in str(route.calls.last.request.url)


@pytest.mark.asyncio
async def test_list_homeworks_pagination_then_short_page(authed_client, respx_mock):
    full = [homework_item(id_=i) for i in range(10)]
    short = [homework_item(id_=100)]

    def handler(request):
        page = int(request.url.params["page"])
        if page == 1:
            return httpx.Response(200, json=full)
        if page == 2:
            return httpx.Response(200, json=short)
        return httpx.Response(200, json=[])

    route = respx_mock.get("/homework/operations/list").mock(side_effect=handler)
    result = await authed_client.homework.list_homeworks()
    assert len(result) == 11
    assert route.call_count == 2


@pytest.mark.asyncio
async def test_list_homeworks_stops_on_empty(authed_client, respx_mock):
    route = respx_mock.get("/homework/operations/list").respond(200, json=[])
    result = await authed_client.homework.list_homeworks()
    assert len(result) == 0
    assert route.call_count == 1


@pytest.mark.asyncio
async def test_create_homework_text_only(authed_client, respx_mock):
    route = respx_mock.post("/homework/operations/create").respond(200, json=UPLOAD_OK)
    result = await authed_client.homework.create_homework(
        id_=101,
        answer_text="solution-text",
        spent_hours="01",
        spent_minutes="15",
    )
    assert result.id == 555
    assert route.called
    content = route.calls.last.request.content
    assert b"answerText" in content
    assert b"solution-text" in content
    assert b"101" in content


@pytest.mark.asyncio
async def test_create_homework_with_file(authed_client, respx_mock, tmp_path: Path):
    file_path = tmp_path / "solution.docx"
    file_path.write_bytes(b"PK\x03\x04fake")
    route = respx_mock.post("/homework/operations/create").respond(200, json=UPLOAD_OK)

    result = await authed_client.homework.create_homework(
        id_=101,
        file_path=str(file_path),
        answer_text="see file",
    )
    assert result.filename == "solution.docx"
    content = route.calls.last.request.content
    assert b"solution.docx" in content
    assert b"PK\x03\x04fake" in content


@pytest.mark.asyncio
async def test_rate_homework_form_payload(authed_client, respx_mock):
    route = respx_mock.post("/homework/evaluation/operations/save").respond(
        200, json=EVAL_OK
    )
    result = await authed_client.homework.rate_homework(
        id_dom_zad=101, mark=5, comment="ok", tags=["good"]
    )
    assert result.mark == 5
    assert result.tags == ["good"]

    body = route.calls.last.request.content.decode()
    assert "EvaluationHomeworkForm" in body
    # JSON внутри form-field
    assert "idDomZad" in body
    assert "101" in body
