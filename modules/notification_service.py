from models import Notification
from storage.repository import Repository


def create_notification(repo: Repository, user_id: int, event_type: str,
                        message: str) -> Notification:
    n = Notification(id=0, user_id=user_id, event_type=event_type, message=message)
    n.id = repo.next_id("notification")
    repo.notifications.append(n)
    return n


def get_notifications(repo: Repository, user_id: int, unread_only: bool = False):
    items = [n for n in repo.notifications if n.user_id == user_id]
    if unread_only:
        items = [n for n in items if not n.is_read]
    return sorted(items, key=lambda n: n.id, reverse=True)


def unread_count(repo: Repository, user_id: int) -> int:
    return sum(1 for n in repo.notifications
               if n.user_id == user_id and not n.is_read)


def mark_read(repo: Repository, notification_id: int) -> None:
    n = next((n for n in repo.notifications if n.id == notification_id), None)
    if n is None:
        raise ValueError("Уведомление не найдено")
    n.is_read = True
    repo.save()


def mark_all_read(repo: Repository, user_id: int) -> int:
    count = 0
    for n in repo.notifications:
        if n.user_id == user_id and not n.is_read:
            n.is_read = True
            count += 1
    repo.save()
    return count