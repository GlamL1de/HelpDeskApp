import csv
import io
from pathlib import Path

TICKET_COLUMNS = [
    ("id", "ID"),
    ("title", "Тема"),
    ("description", "Описание"),
    ("author_id", "Автор (ID)"),
    ("assignee_id", "Исполнитель (ID)"),
    ("category", "Категория"),
    ("priority", "Приоритет"),
    ("status", "Статус"),
    ("created_at", "Создана"),
    ("resolved_at", "Решена"),
    ("resolution_text", "Текст решения"),
]

USER_COLUMNS = [
    ("id", "ID"),
    ("name", "Имя"),
    ("email", "Email"),
    ("role", "Роль"),
]

ACTION_COLUMNS = [
    ("id", "ID"),
    ("timestamp", "Время"),
    ("action_type", "Действие"),
    ("entity_type", "Объект"),
    ("entity_id", "ID объекта"),
    ("result", "Результат"),
    ("user_id", "Пользователь (ID)"),
]


def _rows(items, columns):
    rows = []
    for it in items:
        row = []
        for attr, _ in columns:
            val = getattr(it, attr, "")
            row.append("" if val is None else val)
        rows.append(row)
    return rows


def to_csv(items, columns):
    buf = io.StringIO()
    writer = csv.writer(buf)
    writer.writerow([label for _, label in columns])
    for row in _rows(items, columns):
        writer.writerow(row)
    return buf.getvalue().encode("utf-8-sig")


def to_xlsx(items, columns, sheet_name="Данные"):
    try:
        from openpyxl import Workbook
    except ImportError:
        raise RuntimeError("openpyxl не установлен: python -m pip install openpyxl")
    wb = Workbook()
    ws = wb.active
    ws.title = sheet_name
    ws.append([label for _, label in columns])
    for row in _rows(items, columns):
        ws.append([str(v) for v in row])
    buf = io.BytesIO()
    wb.save(buf)
    return buf.getvalue()


def tickets_to_csv(tickets):
    return to_csv(tickets, TICKET_COLUMNS)


def tickets_to_xlsx(tickets):
    return to_xlsx(tickets, TICKET_COLUMNS, "Заявки")


def users_to_csv(users):
    return to_csv(users, USER_COLUMNS)


def actions_to_csv(actions):
    return to_csv(actions, ACTION_COLUMNS)


def analytics_report_to_csv(report) -> bytes:
    buf = io.StringIO()
    writer = csv.writer(buf)
    writer.writerow(["Показатель", "Значение"])
    writer.writerow(["Всего заявок", report["total"]])
    writer.writerow(["Среднее время решения (ч)", report["avg_resolution_hours"]])
    writer.writerow(["Открытых заявок, %", report["open_rate"]])
    writer.writerow([])
    writer.writerow(["Статус", "Количество"])
    for k, v in report["by_status"].items():
        writer.writerow([k, v])
    writer.writerow([])
    writer.writerow(["Приоритет", "Количество"])
    for k, v in report["by_priority"].items():
        writer.writerow([k, v])
    writer.writerow([])
    writer.writerow(["Категория", "Количество"])
    for k, v in report["by_category"].items():
        writer.writerow([k, v])
    writer.writerow([])
    writer.writerow(["Агент (ID)", "Решено"])
    for k, v in report["agent_performance"].items():
        writer.writerow([k, v])
    writer.writerow([])
    writer.writerow(["Дата", "Количество"])
    for k, v in report["per_day"].items():
        writer.writerow([k, v])
    return buf.getvalue().encode("utf-8-sig")


def save_export(data_bytes: bytes, path):
    try:
        p = Path(path)
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_bytes(data_bytes)
        return p
    except OSError as e:
        raise RuntimeError(f"Ошибка сохранения файла: {e}")