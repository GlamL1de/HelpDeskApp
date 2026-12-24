# TEST_REPORT

- **Дата:** 22.12.2026
- **Окружение:** Windows, Python 3.15.2
- **Команда:** `python -m unittest discover -s tests -v`
- **Результат:** 71 тест, 71 OK, ошибок нет
- **Время выполнения:** 4.126 s

## Результаты выполнения

```text
test_61_archive_closed_ticket (test_archive_restore.ArchiveRestoreTests.test_61_archive_closed_ticket) ... ok
test_62_restore_archived_ticket (test_archive_restore.ArchiveRestoreTests.test_62_restore_archived_ticket) ... ok
test_63_archive_not_closed_forbidden (test_archive_restore.ArchiveRestoreTests.test_63_archive_not_closed_forbidden) ... ok
test_64_archive_already_archived_forbidden (test_archive_restore.ArchiveRestoreTests.test_64_archive_already_archived_forbidden) ... ok
test_65_restore_not_archived_forbidden (test_archive_restore.ArchiveRestoreTests.test_65_restore_not_archived_forbidden) ... ok
test_66_restore_author_deleted_conflict (test_archive_restore.ArchiveRestoreTests.test_66_restore_author_deleted_conflict) ... ok
test_67_archive_persists_after_reload (test_archive_restore.ArchiveRestoreTests.test_67_archive_persists_after_reload) ... ok
test_68_archive_without_permission (test_archive_restore.ArchiveRestoreTests.test_68_archive_without_permission) ... ok
test_69_restore_without_permission (test_archive_restore.ArchiveRestoreTests.test_69_restore_without_permission) ... ok
test_70_archived_hidden_by_default (test_archive_restore.ArchiveRestoreTests.test_70_archived_hidden_by_default) ... ok
test_71_history_preserved (test_archive_restore.ArchiveRestoreTests.test_71_history_preserved) ... ok
test_29_password_not_plain (test_auth_rbac.AuthRbacTests.test_29_password_not_plain) ... ok
test_30_authenticate_ok (test_auth_rbac.AuthRbacTests.test_30_authenticate_ok) ... ok
test_31_authenticate_wrong_password (test_auth_rbac.AuthRbacTests.test_31_authenticate_wrong_password) ... ok
test_32_authenticate_unknown_user (test_auth_rbac.AuthRbacTests.test_32_authenticate_unknown_user) ... ok
test_33_duplicate_username_rejected (test_auth_rbac.AuthRbacTests.test_33_duplicate_username_rejected) ... ok
test_34_blocked_user_cannot_login (test_auth_rbac.AuthRbacTests.test_34_blocked_user_cannot_login) ... ok
test_35_unblock_restores_login (test_auth_rbac.AuthRbacTests.test_35_unblock_restores_login) ... ok
test_36_change_password (test_auth_rbac.AuthRbacTests.test_36_change_password) ... ok
test_37_change_password_wrong_old (test_auth_rbac.AuthRbacTests.test_37_change_password_wrong_old) ... ok
test_38_has_permission_matrix (test_auth_rbac.AuthRbacTests.test_38_has_permission_matrix) ... ok
test_39_require_permission_raises (test_auth_rbac.AuthRbacTests.test_39_require_permission_raises) ... ok
test_40_cannot_block_last_admin (test_auth_rbac.AuthRbacTests.test_40_cannot_block_last_admin) ... ok
test_41_cannot_demote_last_admin (test_auth_rbac.AuthRbacTests.test_41_cannot_demote_last_admin) ... ok
test_42_client_sees_only_own (test_auth_rbac.AuthRbacTests.test_42_client_sees_only_own) ... ok
test_43_admin_sees_all (test_auth_rbac.AuthRbacTests.test_43_admin_sees_all) ... ok
test_44_notification_on_assign (test_auth_rbac.AuthRbacTests.test_44_notification_on_assign) ... ok
test_45_unread_count (test_auth_rbac.AuthRbacTests.test_45_unread_count) ... ok
test_46_mark_all_read (test_auth_rbac.AuthRbacTests.test_46_mark_all_read) ... ok
test_47_notification_persists (test_auth_rbac.AuthRbacTests.test_47_notification_persists) ... ok
test_10_closed_ticket_no_comment (test_helpdesk.HelpDeskTests.test_10_closed_ticket_no_comment) ... ok
test_11_assign_missing_ticket (test_helpdesk.HelpDeskTests.test_11_assign_missing_ticket) ... ok
test_12_assign_not_new_ticket (test_helpdesk.HelpDeskTests.test_12_assign_not_new_ticket) ... ok
test_13_update_ticket (test_helpdesk.HelpDeskTests.test_13_update_ticket) ... ok
test_14_delete_user_with_tickets_forbidden (test_helpdesk.HelpDeskTests.test_14_delete_user_with_tickets_forbidden) ... ok
test_15_persistence_after_reload (test_helpdesk.HelpDeskTests.test_15_persistence_after_reload) ... ok
test_16_build_queue_excludes_closed (test_helpdesk.HelpDeskTests.test_16_build_queue_excludes_closed) ... ok
test_17_create_duplicate_ticket_forbidden (test_helpdesk.HelpDeskTests.test_17_create_duplicate_ticket_forbidden) ... ok
test_18_archive_only_closed (test_helpdesk.HelpDeskTests.test_18_archive_only_closed) ... ok
test_19_next_id_not_burned_on_error (test_helpdesk.HelpDeskTests.test_19_next_id_not_burned_on_error) ... ok
test_1_create_ticket (test_helpdesk.HelpDeskTests.test_1_create_ticket) ... ok
test_20_update_closed_ticket_forbidden (test_helpdesk.HelpDeskTests.test_20_update_closed_ticket_forbidden) ... ok
test_21_sort_desc (test_helpdesk.HelpDeskTests.test_21_sort_desc) ... ok
test_22_multi_filter (test_helpdesk.HelpDeskTests.test_22_multi_filter) ... ok
test_23_analytics_total_and_status (test_helpdesk.HelpDeskTests.test_23_analytics_total_and_status) ... ok
test_24_analytics_avg_resolution (test_helpdesk.HelpDeskTests.test_24_analytics_avg_resolution) ... ok
test_25_export_csv_headers (test_helpdesk.HelpDeskTests.test_25_export_csv_headers) ... ok
test_26_audit_log_on_create (test_helpdesk.HelpDeskTests.test_26_audit_log_on_create) ... ok
test_27_audit_log_persists_after_reload (test_helpdesk.HelpDeskTests.test_27_audit_log_persists_after_reload) ... ok
test_28_audit_before_after_on_update (test_helpdesk.HelpDeskTests.test_28_audit_before_after_on_update) ... ok
test_2_assign_and_resolve (test_helpdesk.HelpDeskTests.test_2_assign_and_resolve) ... ok
test_3_add_comment (test_helpdesk.HelpDeskTests.test_3_add_comment) ... ok
test_4_search_filter (test_helpdesk.HelpDeskTests.test_4_search_filter) ... ok
test_5_bad_email (test_helpdesk.HelpDeskTests.test_5_bad_email) ... ok
test_6_client_cannot_assign (test_helpdesk.HelpDeskTests.test_6_client_cannot_assign) ... ok
test_7_comment_empty (test_helpdesk.HelpDeskTests.test_7_comment_empty) ... ok
test_8_comment_length_500_ok_501_fail (test_helpdesk.HelpDeskTests.test_8_comment_length_500_ok_501_fail) ... ok
test_9_empty_queue_and_repeat_resolve (test_helpdesk.HelpDeskTests.test_9_empty_queue_and_repeat_resolve) ... ok
test_48_import_valid_csv (test_import_bulk_backup.ImportBulkBackupTests.test_48_import_valid_csv) ... ok
test_49_import_empty_file (test_import_bulk_backup.ImportBulkBackupTests.test_49_import_empty_file) ... ok
test_50_import_missing_columns (test_import_bulk_backup.ImportBulkBackupTests.test_50_import_missing_columns) ... ok
test_51_import_empty_field (test_import_bulk_backup.ImportBulkBackupTests.test_51_import_empty_field) ... ok
test_52_import_duplicate (test_import_bulk_backup.ImportBulkBackupTests.test_52_import_duplicate) ... ok
test_53_import_nonexistent_author (test_import_bulk_backup.ImportBulkBackupTests.test_53_import_nonexistent_author) ... ok
test_54_bulk_assign_success (test_import_bulk_backup.ImportBulkBackupTests.test_54_bulk_assign_success) ... ok
test_55_bulk_assign_partial (test_import_bulk_backup.ImportBulkBackupTests.test_55_bulk_assign_partial) ... ok
test_56_bulk_without_permission (test_import_bulk_backup.ImportBulkBackupTests.test_56_bulk_without_permission) ... ok
test_57_bulk_close_and_priority (test_import_bulk_backup.ImportBulkBackupTests.test_57_bulk_close_and_priority) ... ok
test_58_create_backup (test_import_bulk_backup.ImportBulkBackupTests.test_58_create_backup) ... ok
test_59_restore_backup (test_import_bulk_backup.ImportBulkBackupTests.test_59_restore_backup) ... ok
test_60_verify_backup_valid_and_corrupt (test_import_bulk_backup.ImportBulkBackupTests.test_60_verify_backup_valid_and_corrupt) ... ok

----------------------------------------------------------------------
Ran 71 tests in 4.126s

OK
```

## Покрытие сценариев

| № | Сценарий | Тип | Ожидание | Результат |
|---|----------|-----|----------|-----------|
| 1 | Создание заявки | Корректный | status=new | PASS |
| 2 | Взять в работу и решить | Корректный | status=resolved | PASS |
| 3 | Добавление комментария | Корректный | комментарий сохранён | PASS |
| 4 | Фильтр по приоритету high | Корректный | 1 заявка | PASS |
| 5 | Некорректный email | Некорректный | ValueError | PASS |
| 6 | Клиент пытается взять заявку | Некорректный | ValueError | PASS |
| 7 | Пустой комментарий | Некорректный | ValueError | PASS |
| 8 | Длина комментария 500/501 | Граничный | 500 ok, 501 ошибка | PASS |
| 9 | Пустая очередь + повторное решение | Граничный | [] / ValueError | PASS |
| 10 | Комментарий в закрытую заявку | Граничный | ValueError | PASS |
| 11 | Взять несуществующую заявку | Некорректный | ValueError | PASS |
| 12 | Взять заявку повторно | Бизнес-правило | ValueError | PASS |
| 13 | Редактирование заявки | Корректный | поля обновлены | PASS |
| 14 | Удаление пользователя с заявками | Нарушение связей | ValueError | PASS |
| 15 | Сохранение и перезагрузка | Хранение | данные читаются | PASS |
| 16 | Очередь без closed | Исправленная ошибка | [] | PASS |
| 17 | Дубль темы заявки | Бизнес-правило | ValueError | PASS |
| 18 | Архивирование только closed | Бизнес-правило | ValueError / archived | PASS |
| 19 | id не сгорает при ошибке | Граничный | id == 1 | PASS |
| 20 | Редактирование closed | Бизнес-правило | ValueError | PASS |
| 21 | Сортировка по приоритету desc | Корректный | high первым | PASS |
| 22 | Мультифильтр priority+category | Корректный | 1 заявка | PASS |
| 23 | Аналитика total + status | Корректный | 2 / new=2 | PASS |
| 24 | Среднее время решения | Граничный | 0.0 | PASS |
| 25 | Экспорт CSV — заголовки | Экспорт | «Тема», «Статус» | PASS |
| 26 | Журнал: create ticket | Аудит | 1 запись | PASS |
| 27 | Журнал сохраняется после reload | Хранение | ≥1 | PASS |
| 28 | Журнал: before/after update | Аудит | есть before/after | PASS |
| 29 | Пароль не в открытом виде | Безопасность | pbkdf2_sha256$... | PASS |
| 30 | Аутентификация с корректными данными | Корректный | user | PASS |
| 31 | Аутентификация с неверным паролем | Некорректный | ValueError | PASS |
| 32 | Аутентификация неизвестного пользователя | Некорректный | ValueError | PASS |
| 33 | Дубликат логина | Бизнес-правило | ValueError | PASS |
| 34 | Вход заблокированного пользователя | Бизнес-правило | ValueError | PASS |
| 35 | Разблокировка восстанавливает вход | Корректный | user | PASS |
| 36 | Смена пароля | Корректный | новый пароль | PASS |
| 37 | Смена пароля с неверным старым | Некорректный | ValueError | PASS |
| 38 | Матрица прав | RBAC | true/false | PASS |
| 39 | require_permission бросает | RBAC | PermissionError | PASS |
| 40 | Нельзя заблокировать последнего админа | Защита | ValueError | PASS |
| 41 | Нельзя понизить последнего админа | Защита | ValueError | PASS |
| 42 | Клиент видит только свои | Персонализация | 1 заявка | PASS |
| 43 | Админ видит все | Персонализация | 2 заявки | PASS |
| 44 | Уведомление при назначении | Уведомления | ticket_assigned | PASS |
| 45 | Счётчик непрочитанных | Уведомления | 1 | PASS |
| 46 | Отметить все прочитанными | Уведомления | 1 / 0 | PASS |
| 47 | Уведомления сохраняются после reload | Хранение | 1 | PASS |
| 48 | Импорт корректного CSV | Импорт | 2 создано | PASS |
| 49 | Импорт пустого файла | Формат | ошибка | PASS |
| 50 | Отсутствуют обязательные колонки | Формат | ошибка | PASS |
| 51 | Пустое поле в строке | Импорт | 1 ошибка | PASS |
| 52 | Повторный импорт | Дубликаты | 1 дубль | PASS |
| 53 | Несуществующий автор | Бизнес-правило | 1 ошибка | PASS |
| 54 | Массовое назначение — успех | Массовая | 2 ok | PASS |
| 55 | Массовое назначение — частичный отказ | Массовая | 1 ok / 1 fail | PASS |
| 56 | Массовая операция без прав | RBAC | PermissionError | PASS |
| 57 | Массовая смена приоритета + закрытие | Массовая | 2 ok / 0 ok | PASS |
| 58 | Создание резервной копии | Бэкап | файл создан | PASS |
| 59 | Восстановление из копии | Бэкап | 1 заявка | PASS |
| 60 | Проверка копии: корректная и повреждённая | Бэкап | ok / fail | PASS |
| 61 | Архивирование closed заявки | Архивирование | archived + archived_at | PASS |
| 62 | Восстановление из архива | Восстановление | closed, archived_at=None | PASS |
| 63 | Архивирование не closed | Ограничение | ValueError | PASS |
| 64 | Повторное архивирование | Ограничение | ValueError | PASS |
| 65 | Восстановление не архивной | Ограничение | ValueError | PASS |
| 66 | Восстановление при удалённом авторе | Конфликт | ValueError | PASS |
| 67 | Архив сохраняется после reload | Хранение | archived | PASS |
| 68 | Архивирование без прав | RBAC | PermissionError | PASS |
| 69 | Восстановление без прав | RBAC | PermissionError | PASS |
| 70 | Архивные скрыты по умолчанию | Поиск | не в списке | PASS |
| 71 | История сохраняется | Журнал/связи | комментарии и записи есть | PASS |

## Проверка демо-запуска

Команда: `python main.py`

```text
HelpDesk mini. Запуск демонстрации...
=== Сценарий 1: полный жизненный цикл ===
Создана: 1 Не работает принтер new
Взята в работу: in_progress исполнитель: 2
Комментариев: 1
Решена: resolved 2026-12-22T15:32:14
Закрыта: closed
Сводка: {'closed': 1}

=== Сценарий 2: ошибки и границы ===
Ожидаемая ошибка (заявка ещё новая): Решить можно только заявку в работе
Ожидаемая ошибка (длинный комментарий): Комментарий длиннее 500 символов
Поиск high: [2]
Очередь: [2]
Готово. Данные в storage/demo_data.json
```

## Примечания

- Поиск по 1000 заявкам ≤ 2 с — цель из НФТ, отдельным замером не проверялась.
- Ошибок не обнаружено, исправления не требовались.