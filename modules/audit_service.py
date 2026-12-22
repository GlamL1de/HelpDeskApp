from datetime import datetime
from models import ActionLog
from storage.repository import Repository


def log_action(repo: Repository, action_type: str, entity_type: str,
               entity_id, result: str, user_id=None,
               before=None, after=None) -> ActionLog:
    """Добавляет запись в журнал. Сохранение — на вызывающем коде."""
    action = ActionLog(
        id=0,
        timestamp=datetime.now().isoformat(timespec="seconds"),
        action_type=action_type,
        entity_type=entity_type,
        entity_id=entity_id,
        result=result,
        user_id=user_id,
        before=before,
        after=after,
    )
    action.id = repo.next_id("action")
    repo.actions.append(action)
    return action


def list_actions(repo: Repository, action_type=None, entity_type=None,
                 entity_id=None, user_id=None, result=None,
                 date_from=None, date_to=None):
    items = list(repo.actions)
    if action_type:
        items = [a for a in items if a.action_type == action_type]
    if entity_type:
        items = [a for a in items if a.entity_type == entity_type]
    if entity_id is not None:
        items = [a for a in items if a.entity_id == entity_id]
    if user_id is not None:
        items = [a for a in items if a.user_id == user_id]
    if result:
        items = [a for a in items if result in a.result]
    if date_from:
        items = [a for a in items if a.timestamp >= date_from]
    if date_to:
        items = [a for a in items if a.timestamp <= date_to]
    return items