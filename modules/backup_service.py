import json
from datetime import datetime
from pathlib import Path

from modules.audit_service import log_action
from modules.rbac import require_permission
from models import User, Ticket, Comment

DEFAULT_BACKUPS_DIR = Path("storage/backups")


def create_backup(repo, backups_dir=None, actor=None):
    if actor is not None:
        require_permission(actor.role, "user.manage")
    backups_dir = Path(backups_dir) if backups_dir else DEFAULT_BACKUPS_DIR
    backups_dir.mkdir(parents=True, exist_ok=True)

    if not Path(repo.path).exists():
        repo.save()

    now = datetime.now()
    ts = now.strftime("%Y%m%d_%H%M%S")
    unique = now.strftime("%Y%m%d_%H%M%S_%f")
    backup_path = backups_dir / f"backup_{unique}.json"

    backup_path.write_bytes(Path(repo.path).read_bytes())
    return {"path": str(backup_path), "created_at": ts,
            "size": backup_path.stat().st_size}

def list_backups(backups_dir=None):
    backups_dir = Path(backups_dir) if backups_dir else DEFAULT_BACKUPS_DIR
    if not backups_dir.exists():
        return []
    items = []
    for f in sorted(backups_dir.glob("backup_*.json"), reverse=True):
        st = f.stat()
        items.append({
            "name": f.name,
            "path": str(f),
            "size": st.st_size,
            "modified": datetime.fromtimestamp(st.st_mtime).isoformat(timespec="seconds"),
        })
    return items


def verify_backup(path):
    try:
        raw = json.loads(Path(path).read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as e:
        return False, f"Файл не читается как JSON: {e}"

    for key in ("users", "tickets", "comments"):
        if key not in raw:
            return False, f"Отсутствует раздел '{key}'"
        if not isinstance(raw[key], list):
            return False, f"Раздел '{key}' должен быть списком"

    try:
        users = [User.from_dict(x) for x in raw["users"]]
        tickets = [Ticket.from_dict(x) for x in raw["tickets"]]
        comments = [Comment.from_dict(x) for x in raw["comments"]]
    except (KeyError, TypeError, ValueError) as e:
        return False, f"Некорректная структура записи: {e}"

    user_ids = {u.id for u in users}
    ticket_ids = {t.id for t in tickets}

    for t in tickets:
        if t.author_id not in user_ids:
            return False, f"Заявка #{t.id}: автор {t.author_id} не найден"
        if t.assignee_id is not None and t.assignee_id not in user_ids:
            return False, f"Заявка #{t.id}: исполнитель {t.assignee_id} не найден"

    for c in comments:
        if c.ticket_id not in ticket_ids:
            return False, f"Комментарий #{c.id}: заявка {c.ticket_id} не найдена"
        if c.author_id not in user_ids:
            return False, f"Комментарий #{c.id}: автор {c.author_id} не найден"

    return True, "OK"

def restore_backup(repo, backup_path, actor=None, backups_dir=None):
    if actor is not None:
        require_permission(actor.role, "user.manage")
    ok, msg = verify_backup(backup_path)
    if not ok:
        raise ValueError(f"Некорректный файл резервной копии: {msg}")

    safety = create_backup(repo, backups_dir=backups_dir, actor=actor)

    Path(repo.path).write_bytes(Path(backup_path).read_bytes())
    repo.load()

    log_action(repo, "restore_backup", "system", None, "success",
               user_id=actor.id if actor else None,
               after={"from": str(backup_path), "safety": safety["path"]})
    repo.save()
    return {"restored_from": str(backup_path), "safety_backup": safety["path"]}