import json
from datetime import datetime
from pathlib import Path

from modules.audit_service import log_action
from modules.rbac import require_permission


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