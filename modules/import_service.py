import csv
import io

from models import VALID_PRIORITIES
from modules.ticket_service import create_ticket
from modules.audit_service import log_action


TICKET_REQUIRED = {"title", "description", "author_id"}


def parse_tickets_csv(text: str):
    """Parse CSV text -> (columns, rows, error)."""
    try:
        reader = csv.DictReader(io.StringIO(text))
        cols = reader.fieldnames
        if not cols:
            return [], [], "Файл пуст или не содержит заголовков"
        rows = list(reader)
    except csv.Error as e:
        return [], [], f"Ошибка разбора CSV: {e}"
    return cols, rows, None


def preview_tickets_import(repo, text: str):
    """Validate CSV without writing to storage. Returns preview dict."""
    cols, rows, err = parse_tickets_csv(text)
    if err:
        return {"ok": False, "error": err, "columns": [], "total": 0,
                "valid": [], "valid_count": 0,
                "errors": [], "error_count": 0,
                "duplicates": [], "duplicate_count": 0}

    missing = TICKET_REQUIRED - set(cols)
    if missing:
        return {"ok": False,
                "error": f"Отсутствуют обязательные колонки: {', '.join(sorted(missing))}",
                "columns": cols, "total": len(rows),
                "valid": [], "valid_count": 0,
                "errors": [], "error_count": 0,
                "duplicates": [], "duplicate_count": 0}

    errors, duplicates, valid = [], [], []
    seen_in_file = set()

    for i, row in enumerate(rows, start=2):  # row 1 = header
        title = (row.get("title") or "").strip()
        description = (row.get("description") or "").strip()
        author_id_str = (row.get("author_id") or "").strip()

        if not title:
            errors.append({"row": i, "reason": "Пустая тема"})
            continue
        if not description or len(description) < 5:
            errors.append({"row": i, "reason": "Описание слишком короткое (мин 5 символов)"})
            continue
        try:
            author_id = int(author_id_str)
        except (ValueError, TypeError):
            errors.append({"row": i,
                           "reason": f"author_id должно быть числом, получено '{author_id_str}'"})
            continue
        if not any(u.id == author_id for u in repo.users):
            errors.append({"row": i, "reason": f"Автор {author_id} не найден"})
            continue

        priority = (row.get("priority") or "medium").strip().lower() or "medium"
        if priority not in VALID_PRIORITIES:
            errors.append({"row": i, "reason": f"Недопустимый приоритет: {priority}"})
            continue
        category = (row.get("category") or "general").strip() or "general"

        key = (author_id, title.lower())
        if key in seen_in_file:
            duplicates.append({"row": i, "reason": "Дубль в файле (тот же автор и тема)"})
            continue
        if any(t.author_id == author_id and t.title.lower() == title.lower()
               and t.status not in ("closed", "archived")
               for t in repo.tickets):
            duplicates.append({"row": i, "reason": "Дубль с существующей заявкой"})
            continue

        seen_in_file.add(key)
        valid.append({
            "row": i, "title": title, "description": description,
            "author_id": author_id, "category": category, "priority": priority,
        })

    return {"ok": True, "error": None,
            "columns": cols, "total": len(rows),
            "valid": valid, "valid_count": len(valid),
            "errors": errors, "error_count": len(errors),
            "duplicates": duplicates, "duplicate_count": len(duplicates)}


def apply_tickets_import(repo, valid_rows, actor=None):
    created, errors = 0, []
    for row in valid_rows:
        try:
            create_ticket(repo, row["author_id"], row["title"], row["description"],
                          row["category"], row["priority"], actor=actor)
            created += 1
        except (ValueError, PermissionError) as e:
            errors.append({"row": row.get("row"), "reason": str(e)})
    log_action(repo, "bulk_import", "ticket", None,
               f"created {created}, errors {len(errors)}",
               user_id=actor.id if actor else None,
               after={"created": created, "errors": len(errors)})
    repo.save()
    return {"created": created, "errors": errors}