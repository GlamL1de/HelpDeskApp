# CHANGELOG

## КТ3 — хранение и CRUD

### Новый функционал
- Добавлен статус `archived` для заявок.
- `update_ticket` — редактирование темы, описания, категории, приоритета.
- `archive_ticket` — архивирование закрытой заявки.
- `update_user`, `delete_user`, `list_users`.
- `delete_comment`.
- Проверка дублей заявок по теме и автору среди активных.
- Запрет удаления пользователя с заявками или комментариями.
- `Repository.load` различает типы ошибок и сохраняет `load_error`.

### Исправленные ошибки
- `next_id` больше не «сгорает» при ошибке валидации: объект создаётся с временным id, id присваивается после проверок.
- `build_queue` исключает `closed` и `archived`.

### Проверка
- Добавлены тесты 11–15, все проходят.
- Повторный запуск `python main.py` не падает.

## КТ4 — рефакторинг и тестирование

### Рефакторинг
- Поиск сущностей вынесен в `modules/helpers.py` (`find_*`, `require_*`).
- Убраны неиспользуемые импорты.
- `repository.load` не глотает все исключения через `except Exception`.

### Новые тесты
- `test_16_build_queue_excludes_closed` — воспроизводит исправленную ошибку.
- `test_17_create_duplicate_ticket_forbidden`.
- `test_18_archive_only_closed`.
- `test_19_next_id_not_burned_on_error`.
- `test_20_update_closed_ticket_forbidden`.

### Результаты
- 20 тестов, 20 OK.
- `docs/TEST_REPORT.md` актуализирован.

## КТ5 — интерфейс и интеграция

### Новый функционал
- `app.py` на Streamlit: экраны «Заявки», «Пользователи», «Отчёты».
- Навигация через боковую панель.
- Создание, редактирование, удаление пользователей.
- Создание заявок, фильтры, карточка заявки.
- Взять в работу, решить, закрыть, архивировать.
- Комментарии: добавление и удаление.
- Отображение ошибок через `st.error`.
- Обработка пустых списков через `st.info`.

### Сквозной сценарий
Создать заявку → взять в работу → добавить комментарий → решить → закрыть → архивировать.
Отдельно проверено: решение новой заявки и комментарий к закрытой дают ошибку.

### Документация
- `README.md` обновлён: стек, установка, запуск, структура, функционал.
- Добавлены скриншоты в `docs/screenshots/`.

## КТ6 — журнал действий, поиск, фильтры, сортировка

### Новый функционал
- Сущность `ActionLog` в `models.py`, хранение в `repo.actions`.
- `modules/audit_service.py`: `log_action`, `list_actions` с фильтрами.
- Логирование в `ticket_service`, `user_service`, `comment_service`, with before/after.
- `search_tickets`: фильтры `author_id`, `assignee_id`, `date_from`, `date_to`; сортировка `sort_by` и `sort_order`.

## КТ7 — аналитика

### Новый функционал
- `modules/analytics_service.py`: total, by_status, by_priority, by_category, avg_resolution_hours, agent_performance, per_day, open_rate.
- Поддержка периода `date_from`/`date_to`.

## КТ8 — экспорт

### Новый функционал
- `modules/export_service.py`: `tickets_to_csv`, `tickets_to_xlsx`, `users_to_csv`, `actions_to_csv`, `analytics_report_to_csv`.
- UTF-8 BOM для кириллицы в Excel, русские названия столбцов.

## КТ9 — UI, тестовые данные, документация

### Новый функционал
- Streamlit-страницы «Аналитика» и «Журнал».
- На «Заявках»: сортировка, дополнительные фильтры, счётчик, экспорт, пустое состояние.
- Подтверждение удаления пользователя.
- `scripts/seed_data.py` — 35 заявок.
- 8 новых тестов (21–28).

### Результаты
- 28 тестов, 28 OK.
- README и TEST_REPORT обновлены.

## КТ10 — аутентификация и управление пользователями

### Новый функционал
- `User`: поля `username`, `password_hash`, `is_blocked`.
- `modules/auth_service.py`: PBKDF2-SHA256 хэширование (`hash_password`, `verify_password`).
- `register_account` — регистрация с логином и паролем.
- `authenticate` — проверка логина/пароля/блокировки.
- `change_password` — смена пароля с проверкой старого.
- `block_user`, `unblock_user`, `change_role`.
- Проверка уникальности логина.
- `scripts/seed_data.py` создаёт пользователей с паролями.

### Проверка
- 19 новых тестов (29–47) в `tests/test_auth_rbac.py`, все проходят.

## КТ11 — роли и разграничение прав

### Новый функционал
- `modules/rbac.py`: матрица прав `PERMISSIONS`, `has_permission`, `require_permission`.
- Проверки на уровне бизнес-логики: `assign/resolve/close/archive/update/block/change_role/delete`.
- `docs/PERMISSIONS.md` — матрица прав.

## КТ12 — персонализация и админ-панель

### Новый функционал
- `search_tickets(..., viewer=...)`: client — свои, agent — назначенные/свои/новые, admin — все.
- `list_users_filtered`, `user_statistics`.
- Streamlit-страница «Админ-панель»: поиск, роли, блокировка, удаление, активность.
- Защита от блокировки/понижения/удаления последнего активного администратора.

## КТ13 — уведомления

### Новый функционал
- Сущность `Notification` в `models.py`, хранение в `repo.notifications`.
- `modules/notification_service.py`: `create_notification`, `get_notifications`, `unread_count`, `mark_read`, `mark_all_read`.
- Автоматические уведомления: `ticket_assigned`, `ticket_resolved`, `ticket_closed`, `comment_added`.
- Страница «Уведомления» с фильтром, счётчиком и «Отметить все прочитанными».
- Уведомления сохраняются после перезапуска.

### Документация
- `docs/PERMISSIONS.md`, `docs/ER.md`, обновлён `README.md`.

## КТ14 — импорт данных из CSV

### Новый функционал
- `modules/import_service.py`: `preview_tickets_import` (проверка структуры, обязательных полей, типов, дублей) и `apply_tickets_import`.
- Ошибки и дубликаты возвращаются с номерами строк и причинами.
- Некорректные данные не попадают в хранилище; повторный импорт того же файла не создаёт дубликатов.
- Страница «Импорт» в UI: загрузка файла, предпросмотр, подтверждение, отчёт.

### Проверка
- Тесты 48–53, все проходят.
- Примеры файлов в `examples/`.

## КТ15 — массовые операции

### Новый функционал
- `modules/bulk_service.py`: `bulk_assign_tickets`, `bulk_close_tickets`, `bulk_change_priority`.
- Проверка прав на уровне бизнес-логики (`require_permission`).
- Результат по каждой записи: успешные и отклонённые с причиной.
- Запись в журнал действий: `bulk_assign`, `bulk_close`, `bulk_priority`.
- Страница «Массовые операции» в UI: мультивыбор, выбор операции, подтверждение.

### Проверка
- Тесты 54–57, все проходят.

## КТ16 — резервные копии

### Новый функционал
- `modules/backup_service.py`: `create_backup`, `list_backups`, `verify_backup`, `restore_backup`.
- Ручное создание копии, список с датами, проверка корректности, восстановление с предварительной страховочной копией.
- Страница «Резервные копии» (только admin).

### Проверка
- Тесты 58–60, все проходят.

## КТ17 — тесты и документация

### Новый функционал
- `tests/test_import_bulk_backup.py` — 12 тестов (48–60).
- Обновлены `README.md`, `CHANGELOG.md`, `docs/TEST_REPORT.md`.
- Примеры CSV-файлов в `examples/`.

### Результаты
- 60 тестов, 60 OK.