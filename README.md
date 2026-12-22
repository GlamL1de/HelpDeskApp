# HelpDesk Mini

Учебный проект: система технической поддержки (HelpDesk) для малого бизнеса.

## Назначение

Учёт обращений пользователей: создание заявок, назначение агента, комментарии,
жизненный цикл `new → in_progress → resolved → closed → archived`,
поиск, фильтрация и отчёты.

## Технологический стек

- Python 3.11+
- JSON-хранилище (`storage/data.json`)
- Streamlit — пользовательский интерфейс
- unittest / pytest — тесты
- Git

## Структура

- `models.py` — сущности `User`, `Ticket`, `Comment`
- `modules/` — бизнес-логика: `ticket_service`, `comment_service`,
  `user_service`, `report_service`, `helpers`
- `storage/repository.py` — чтение/запись JSON
- `app.py` — Streamlit-интерфейс
- `demo.py`, `main.py` — демонстрационный режим
- `tests/` — автоматизированные тесты
- `docs/` — описание проекта, отчёт тестирования, скриншоты

## Установка зависимостей

```bash
python -m pip install -r requirements.txt
```

## Настройка хранилища
Хранилище — файл storage/data.json. Он создаётся автоматически при первом
запуске и не коммитится в Git (см. .gitignore). Для демо используется
storage/demo_data.json.

## Запуск
Демо-режим:

```bash
python main.py
```

Веб-интерфейс:

```bash
python -m streamlit run app.py
```

## Функционал

- Пользователи: client / agent / admin, создание, редактирование, удаление
- Заявки: создание, редактирование, поиск, фильтрация
- Жизненный цикл: new → in_progress → resolved → closed → archived
- Комментарии: добавление, просмотр, удаление
- Отчёты: сводка по статусам, приоритетам, нагрузке агентов, очередь
- Обработка ошибок: дубли, несуществующие объекты, нарушения связей

## Тесты
```bash
python -m unittest discover -s tests -v
# или
python -m pytest -q
```