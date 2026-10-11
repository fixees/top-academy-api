# Эндпоинты ITTOPAcademy API

Базовый URL: `https://msapi.top-academy.ru/api/v2`.

Источники:
- коллекция Postman **ITTOPAcademy API**;
- разбор journal SPA (`journal.top-academy.ru`, бандлы `_app` / `_vendor`, 2026-10).

Методы в таблице — по вызовам SPA (где неоднозначно указаны оба). SDK: `ittop-academy-api`.

## Auth

| Метод | Путь | SDK | Описание |
|-------|------|-----|----------|
| POST | `/auth/login` | `authmanager.login` / `AuthManager.login` | Вход студента |
| POST | `/auth/logout` | `authmanager.logout` | Выход (есть в SDK, в SPA-бандле не встретился) |
| POST | `/auth/refresh` | `authmanager.refresh` / `AuthManager.refresh` | Обновление access_token |
| POST | `/auth/file-token` | `authmanager.file_token` | Токен для FS |
| POST | `/auth/handoff` | `authmanager.handoff` | Handoff-сессия |
| POST | `/auth/reset-password` | `authmanager.reset_password` | Сброс пароля |
| POST | `/auth/login-admin` | `authmanager.login_admin` | Вход админа |
| POST | `/auth/login-as-child` | `authmanager.login_as_child` | Вход как ребёнок |
| POST | `/auth/login-as-student` | `authmanager.login_as_student` | Вход как студент (impersonation) |
| POST | `/auth/login-market-admin` | `authmanager.login_market_admin` | Market admin |
| POST | `/auth/logout-as-student` | `authmanager.logout_as_student` | Выход из impersonation |

## Dashboard / Рейтинг / Метрики

| Метод | Путь | SDK |
|-------|------|-----|
| GET | `/dashboard/progress/leader-stream-points` | `rating.get_leader_stream_points` |
| GET | `/dashboard/progress/leader-stream` | `rating.get_leader_stream` |
| GET | `/dashboard/progress/leader-group-points` | `rating.get_leader_group_points` |
| GET | `/dashboard/progress/leader-group` | `rating.get_group_leaders` |
| GET | `/dashboard/progress/activity` | `metrics.get_activity` |
| GET | `/dashboard/progress/academic-performance` | `metrics.get_academic_performance` |
| GET | `/dashboard/progress/attendance-statistic` | `metrics.get_attendance_statistic` |
| GET | `/dashboard/info/future-exams` | `metrics.get_future_exams` |
| GET | `/dashboard/chart/progress` | `metrics.get_progress_chart` |
| GET | `/dashboard/chart/attendance` | `metrics.get_attendance` |
| GET | `/dashboard/chart/average-progress` | `metrics.get_average_grade` |

## Homework

| Метод | Путь | SDK |
|-------|------|-----|
| GET | `/count/homework` | `homework.get_counters` / `count.get_homework_count` |
| GET | `/homework/settings/group-history` | `homework.get_group_history` |
| POST | `/homework/operations/has-material` | `homework.has_material` |
| GET | `/homework/operations/list` | `homework.list_homeworks` |
| POST | `/homework/operations/create` | `homework.create_homework` |
| POST | `/homework/operations/delete` | `homework.delete_homework` |
| GET | `/homework/evaluation/operations/get-tags` | `homework.get_evaluation_tags` |
| GET | `/homework/evaluation/operations/get` | `homework.get_info` |
| POST | `/homework/evaluation/operations/save` | `homework.rate_homework` |

## Count

| Метод | Путь | SDK |
|-------|------|-----|
| GET | `/count/page-counters` | `count.get_page_counters` |
| GET | `/count/library` | `count.get_library_count` |
| GET | `/count/homework` | `count.get_homework_count` |
| POST | `/count/set-view-materials` | `count.set_view_materials` |

## Library

| Метод | Путь | SDK |
|-------|------|-----|
| GET | `/library/quiz/opened-interview` | `library.get_opened_interview` |
| POST | `/library/quiz/run` | `library.quiz_run` |
| POST | `/library/quiz/finish` | `library.quiz_finish` |
| POST | `/library/quiz/delay-interview` | `library.quiz_delay_interview` |
| GET | `/library/quiz/get-time-between-retries` | `library.quiz_get_time_between_retries` |
| GET | `/library/operations/list` | `library.list_` |
| GET | `/library/operations/list-all` | `library.list_all` |
| POST | `/library/operations/check-url` | `library.check_url` |
| GET | `/library/operations/quizzes-academic-debt` | `library.quizzes_academic_debt` |
| POST | `/library/operations/set-use-material` | `library.set_use_material` |

## Payment

| Метод | Путь | SDK |
|-------|------|-----|
| HEAD/POST | `/payment/epay/link` | `payment.check_epay_link` / `create_epay_link` |
| GET | `/payment/operations/schedule` | `payment.get_schedule` |
| GET | `/payment/operations/index` | `payment.get_index` |
| GET | `/payment/operations/history` | `payment.get_history` |
| GET | `/payment/operations/check-cancellation` | `payment.check_cancellation` |
| POST | `/payment/operations/contract` | `payment.get_contract` |
| POST | `/payment/operations/link` | `payment.create_link` |
| GET | `/payment/operations/download-requisites` | `payment.download_requisites` |

## Profile / Progress

| Метод | Путь | SDK |
|-------|------|-----|
| GET | `/profile/statistic/student-achievements` | `profile.get_student_achievements` |
| GET/POST | `/profile/operations/settings` | `profile.get_settings` / `update_settings` |
| POST | `/profile/operations/change-password` | `profile.change_password` |
| POST | `/profile/operations/change-personal-data` | `profile.change_personal_data` |
| GET | `/progress/operations/student-visits` | `progress.get_student_visits` |
| GET | `/progress/operations/student-exams` | `progress.get_student_exams` |
| GET | `/progress/operations/plan-url` | `progress.get_plan_url` |
| GET | `/progress/operations/school-quarterly-grades` | `progress.get_school_quarterly_grades` |
| POST | `/progress/operations/student-exams-file` | `progress.upload_student_exams_file` |

## Portfolio

| Метод | Путь | SDK |
|-------|------|-----|
| GET | `/portfolio/operations/list` | `portfolio.list_` |
| GET | `/portfolio/operations/design-teachers` | `portfolio.get_design_teachers` |
| GET | `/portfolio/operations/design-specs` | `portfolio.get_design_specs` |
| GET | `/portfolio/operations/history` | `portfolio.get_history` |
| POST | `/portfolio/operations/create` | `portfolio.create` |
| POST | `/portfolio/operations/delete` | `portfolio.delete` |

## Settings

| Метод | Путь | SDK |
|-------|------|-----|
| GET | `/settings/user-info` | `user.get_info` |
| GET | `/settings/history-specs` | `settings_extra.get_history_specs` |
| GET | `/settings/group-specs` | `settings_extra.get_group_specs` |
| GET | `/settings/public-forms` | `settings_extra.get_public_forms` |
| GET | `/settings/public-specs` | `settings_extra.get_public_specs` |
| POST | `/settings/change-current-group` | `settings_extra.change_current_group` |
| GET | `/settings/admin-groups` | `settings_extra.get_admin_groups` |
| GET | `/settings/admin-group-students` | `settings_extra.get_admin_group_students` |

## Schedule

| Метод | Путь | SDK |
|-------|------|-----|
| GET | `/schedule/operations/get-month` | `schedule.get_schedule_month` |
| GET | `/schedule/operations/get-by-date` | `schedule.get_schedule_day` |
| GET | `/schedule/operations/get-by-date-range` | `schedule.get_by_date_range` |
| GET | `/schedule/operations/month-events` | `schedule.get_month_events` |

## Contacts / Reviews / Feedback / News / Signal / Story / Public / Files

| Метод | Путь | SDK |
|-------|------|-----|
| GET | `/contacts/mailing/check-confirmation` | `contacts.check_mailing_confirmation` |
| GET | `/contacts/mailing/check-unsubscription-key` | `contacts.check_unsubscription_key` |
| POST | `/contacts/mailing/confirm` | `contacts.confirm_mailing` |
| POST | `/contacts/mailing/delay-confirmation` | `contacts.delay_confirmation` |
| GET | `/contacts/mailing/emails-list` | `contacts.emails_list` |
| POST | `/contacts/mailing/send-confirmation` | `contacts.send_confirmation` |
| POST | `/contacts/mailing/unsubscribe` | `contacts.unsubscribe` |
| GET | `/contacts/operations/index` | `contacts.get_contacts` |
| POST | `/contacts/operations/send-ceo` | `contacts.send_ceo` |
| POST | `/contacts/operations/send-teach` | `contacts.send_teach` |
| POST | `/contacts/sms/send-code` | `contacts.sms_send_code` |
| POST | `/contacts/sms/verified-phone` | `contacts.sms_verified_phone` |
| GET | `/reviews/index/list` | `reviews.list_` |
| GET | `/reviews/index/instruction` | `reviews.get_instruction` |
| GET | `/feedback/students/evaluate-lesson-list` | `feedback.get_evaluate_lesson_list` |
| POST | `/feedback/students/evaluate-lesson` | `feedback.evaluate_lesson` |
| POST | `/feedback/students/evaluate-academy-day` | `feedback.evaluate_academy_day` |
| POST | `/feedback/students/comment-academy-day` | `feedback.comment_academy_day` |
| GET | `/feedback/social-review/get-review-list` | `feedback.get_social_reviews` |
| POST | `/feedback/social-review/screen-review` | `feedback.screen_review` |
| GET | `/news/operations/latest-news` | `news.get_latest` |
| GET | `/news/operations/count-unread` | `news.count_unread` |
| GET | `/news/operations/detail-news` | `news.detail` |
| POST | `/news/operations/set-view` | `news.set_view` |
| GET | `/signal/operations/signals-list` | `signal.list_` |
| GET | `/signal/operations/count-unread` | `signal.count_unread` |
| POST | `/signal/operations/create` | `signal.create` |
| POST | `/signal/operations/update` | `signal.update` |
| POST | `/signal/operations/delete` | `signal.delete` |
| POST | `/signal/operations/approve` | `signal.approve` |
| POST | `/signal/operations/set-to-work` | `signal.set_to_work` |
| POST | `/signal/operations/set-view` | `signal.set_view` |
| GET | `/signal/operations/get-reference-data` | `signal.get_reference_data` |
| GET | `/signal/operations/get-reference-status` | `signal.get_reference_status` |
| GET | `/signal/operations/problems-list` | `signal.problems_list` |
| GET | `/signal/operations/signals-comments` | `signal.signals_comments` |
| GET | `/story/operations/get-stories` | `story.get_stories` |
| GET | `/story/operations/get-login-page-stories` | `story.get_login_page_stories` |
| POST | `/story/operations/send-lead` | `story.send_lead` |
| GET | `/public/languages` | `public.get_languages` |
| GET | `/public/cities` | `public.get_cities` |
| GET | `/public/tags` | `public.get_tags` |
| GET | `/public/translations` | `public.get_translations` |
| GET | `/files/operations/get` | `files.get_file_url` |

## Файлы ДЗ (вне msapi)

Скачивание материалов обычно идёт на `https://fs.top-academy.ru/...` или `storage.yandexcloud.net` (см. `file_path` в homework). Для FS может понадобиться `POST /auth/file-token`.
