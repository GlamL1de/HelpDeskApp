# TEST_REPORT

- **Дата:** 22.12.2026
- **Окружение:** Windows, Python 3.15.2
- **Команда:** `python -m unittest discover -s tests -v`
- **Результат:** 20 тестов, 20 OK, ошибок нет
- **Время выполнения:** 0.083 s

## Результаты выполнения

```text
test_1_create_ticket ... ok
test_2_assign_and_resolve ... ok
test_3_add_comment ... ok
test_4_search_filter ... ok
test_5_bad_email ... ok
test_6_client_cannot_assign ... ok
test_7_comment_empty ... ok
test_8_comment_length_500_ok_501_fail ... ok
test_9_empty_queue_and_repeat_resolve ... ok
test_10_closed_ticket_no_comment ... ok
test_11_assign_missing_ticket ... ok
test_12_assign_not_new_ticket ... ok
test_13_update_ticket ... ok
test_14_delete_user_with_tickets_forbidden ... ok
test_15_persistence_after_reload ... ok
test_16_build_queue_excludes_closed ... ok
test_17_create_duplicate_ticket_forbidden ... ok
test_18_archive_only_closed ... ok
test_19_next_id_not_burned_on_error ... ok
test_20_update_closed_ticket_forbidden ... ok

----------------------------------------------------------------------
Ran 20 tests in 0.083s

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