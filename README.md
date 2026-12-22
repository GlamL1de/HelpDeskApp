# HelpDesk Mini

Учебный проект: система технической поддержки (HelpDesk) для малого бизнеса.

## Возможности

- Пользователи: client / agent / admin
- Создание заявок и комментариев
- Жизненный цикл: new → in_progress → resolved → closed
- Поиск и фильтрация по статусу, приоритету, категории
- Сохранение данных в JSON

## Запуск

```bash
python main.py
```

Демо создаёт `storage/demo_data.json`. При повторном запуске файл пересоздаётся.

## Тесты

```bash
python -m unittest discover -s tests -v
# или
pytest -q
```

## Структура

- `models.py` — сущности `User`, `Ticket`, `Comment`
- `modules/` — бизнес-логика, не зависит от GUI
- `storage/` — JSON-хранилище
- `tests/` — 10 сценариев
- `docs/` — описание проекта и отчёт тестирования

## Документация

- `docs/project_description.md` — анализ, требования, архитектура, алгоритмы, план
- `docs/TEST_REPORT.md` — результаты тестирования