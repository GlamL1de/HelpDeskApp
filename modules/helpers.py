from typing import Optional

from models import User, Ticket, Comment


def find_user(repo, user_id: int) -> Optional[User]:
    return next((u for u in repo.users if u.id == user_id), None)


def require_user(repo, user_id: int) -> User:
    user = find_user(repo, user_id)
    if user is None:
        raise ValueError(f"Пользователь {user_id} не найден")
    return user


def find_ticket(repo, ticket_id: int) -> Optional[Ticket]:
    return next((t for t in repo.tickets if t.id == ticket_id), None)


def require_ticket(repo, ticket_id: int) -> Ticket:
    ticket = find_ticket(repo, ticket_id)
    if ticket is None:
        raise ValueError(f"Заявка {ticket_id} не найдена")
    return ticket


def find_comment(repo, comment_id: int) -> Optional[Comment]:
    return next((c for c in repo.comments if c.id == comment_id), None)


def require_comment(repo, comment_id: int) -> Comment:
    comment = find_comment(repo, comment_id)
    if comment is None:
        raise ValueError(f"Комментарий {comment_id} не найден")
    return comment


def ticket_available_to(ticket, actor):
    if actor is None:
        return True
    if actor.role == "admin":
        return True
    if actor.role == "agent":
        return (ticket.assignee_id == actor.id
                or ticket.author_id == actor.id
                or (ticket.status == "new" and ticket.assignee_id is None))
    if actor.role == "client":
        return ticket.author_id == actor.id
    return False