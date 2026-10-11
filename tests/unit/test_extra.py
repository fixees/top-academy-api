"""Тесты дополнительных эндпоинтов (extra) — smoke по маршрутам."""

import httpx
import pytest
import respx


@pytest.mark.asyncio
@pytest.mark.parametrize(
    "call,method,path",
    [
        ("library.get_opened_interview", "GET", "/library/quiz/opened-interview"),
        ("library.list_", "GET", "/library/operations/list"),
        ("payment.get_schedule", "GET", "/payment/operations/schedule"),
        ("payment.get_index", "GET", "/payment/operations/index"),
        ("payment.get_history", "GET", "/payment/operations/history"),
        ("payment.check_cancellation", "GET", "/payment/operations/check-cancellation"),
        ("profile.get_student_achievements", "GET", "/profile/statistic/student-achievements"),
        ("profile.get_settings", "GET", "/profile/operations/settings"),
        ("progress.get_student_visits", "GET", "/progress/operations/student-visits"),
        ("progress.get_student_exams", "GET", "/progress/operations/student-exams"),
        ("portfolio.list_", "GET", "/portfolio/operations/list"),
        ("portfolio.get_design_teachers", "GET", "/portfolio/operations/design-teachers"),
        ("settings_extra.get_history_specs", "GET", "/settings/history-specs"),
        ("settings_extra.get_group_specs", "GET", "/settings/group-specs"),
        ("contacts.check_mailing_confirmation", "GET", "/contacts/mailing/check-confirmation"),
        ("contacts.get_contacts", "GET", "/contacts/operations/index"),
        ("reviews.list_", "GET", "/reviews/index/list"),
        ("reviews.get_instruction", "GET", "/reviews/index/instruction"),
        ("feedback.get_evaluate_lesson_list", "GET", "/feedback/students/evaluate-lesson-list"),
        ("feedback.get_social_reviews", "GET", "/feedback/social-review/get-review-list"),
        ("news.get_latest", "GET", "/news/operations/latest-news"),
        ("signal.list_", "GET", "/signal/operations/signals-list"),
        ("story.get_stories", "GET", "/story/operations/get-stories"),
        ("public.get_languages", "GET", "/public/languages"),
    ],
)
async def test_extra_get_endpoints(authed_client, respx_mock, call, method, path):
    route = respx_mock.request(method, path).respond(200, json={"ok": True, "path": path})
    obj_name, method_name = call.split(".", 1)
    endpoint = getattr(authed_client, obj_name)
    fn = getattr(endpoint, method_name)
    result = await fn()
    assert result["ok"] is True
    assert route.called


@pytest.mark.asyncio
async def test_portfolio_design_specs_with_id(authed_client, respx_mock):
    route = respx_mock.get("/portfolio/operations/design-specs").respond(
        200, json=[{"id": 3}]
    )
    data = await authed_client.portfolio.get_design_specs(id_spec=3)
    assert data == [{"id": 3}]
    assert "id=3" in str(route.calls.last.request.url)


@pytest.mark.asyncio
async def test_files_get_file_url(authed_client, respx_mock):
    route = respx_mock.get("/files/operations/get").respond(
        200, json={"url": "https://fs.example/file"}
    )
    data = await authed_client.files.get_file_url("abc")
    assert data["url"].startswith("https://")
    assert "id=abc" in str(route.calls.last.request.url)


@pytest.mark.asyncio
async def test_payment_check_epay_link_ok(authed_client, respx_mock):
    respx_mock.head("/payment/epay/link").respond(200)
    result = await authed_client.payment.check_epay_link()
    assert result == {"ok": True, "status": 200}


@pytest.mark.asyncio
async def test_payment_check_epay_link_fail(authed_client, respx_mock):
    respx_mock.head("/payment/epay/link").respond(404)
    result = await authed_client.payment.check_epay_link()
    assert result == {"ok": False}


@pytest.mark.asyncio
async def test_library_list_params(authed_client, respx_mock):
    route = respx_mock.get("/library/operations/list").respond(200, json=[])
    await authed_client.library.list_(material_type=3, recommended_type=1)
    url = str(route.calls.last.request.url)
    assert "material_type=3" in url
    assert "recommended_type=1" in url
