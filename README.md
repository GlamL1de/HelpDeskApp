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

- `models.py` — сущности `User`, `Ticket`, `Comment`, `ActionLog`
- `modules/` — бизнес-логика:
  - `ticket_service` — заявки, поиск, фильтрация, сортировка
  - `comment_service` — комментарии
  - `user_service` — пользователи
  - `report_service` — сводки и очередь
  - `audit_service` — журнал действий
  - `analytics_service` — аналитика
  - `export_service` — экспорт CSV/XLSX
  - `helpers` — поиск и проверка сущностей
- `storage/repository.py` — чтение/запись JSON
- `app.py` — Streamlit-интерфейс
- `demo.py`, `main.py` — демонстрационный режим
- `scripts/seed_data.py` — генерация 35 тестовых заявок
- `tests/` — автоматизированные тесты
- `docs/` — описание проекта, отчёт тестирования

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

## Тестовые данные

```bash
python -m scripts.seed_data
```
Создаёт storage/seed_data.json с 35 заявками для демонстрации поиска,
фильтрации, сортировки и аналитики.

## Функционал

- Пользователи: client / agent / admin, создание, редактирование, удаление
- Заявки: создание, редактирование, поиск по теме/описанию/категории
- Фильтры: статус, приоритет, категория, автор, даты; сортировка asc/desc
- Жизненный цикл: new → in_progress → resolved → closed → archived
- Комментарии: добавление, просмотр, удаление
- Журнал действий: create/update/delete/assign/resolve/close/archive, before/after, фильтры, экспорт
- Аналитика: 8 показателей, период, группировка по категориям, 3 графика, экспорт
- Экспорт: CSV/XLSX заявок, CSV пользователей, CSV журнала, CSV отчёта аналитики
- Отчёты: сводка по статусам, приоритетам, нагрузке агентов, очередь
- Обработка ошибок: дубли, несуществующие объекты, нарушения связей

## Тесты
```bash
python -m unittest discover -s tests -v
# или
python -m pytest -q
```