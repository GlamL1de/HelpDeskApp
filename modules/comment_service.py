from models import Comment
from storage.repository import Repository
from modules.helpers import require_user, require_ticket, require_comment, ticket_available_to
from modules.audit_service import log_action
from modules.notification_service import create_notification
from modules.rbac import require_permission


def add_comment(repo: Repository, ticket_id: int, author_id: int, text: str,
                actor=None) -> Comment:
    ticket = require_ticket(repo, ticket_id)
    if actor is not None:
        require_permission(actor.role, "ticket.comment")
        if not ticket_available_to(ticket, actor):
            raise PermissionError("Нет доступа к заявке")
    require_user(repo, author_id)

    if ticket.status in ("closed", "archived"):
        raise ValueError("Нельзя комментировать закрытую или архивную заявку")
    if not text or not text.strip():
        raise ValueError("Текст комментария не может быть пустым")
    if len(text.strip()) > 500:
        raise ValueError("Комментарий длиннее 500 символов")

    draft = Comment(id=0, ticket_id=ticket_id, author_id=author_id,
                    text=text.strip())
    draft.id = repo.next_id("comment")
    repo.comments.append(draft)
    log_action(repo, "create", "comment", draft.id, "success",
               user_id=actor.id if actor else author_id,
               after={"ticket_id": ticket_id, "text": draft.text})
    targets = set()
    if ticket.author_id != author_id:
        targets.add(ticket.author_id)
    if ticket.assignee_id and ticket.assignee_id != author_id:
        targets.add(ticket.assignee_id)
    for uid in targets:
        create_notification(repo, uid, "comment_added",
                            f"Новый комментарий к заявке #{ticket.id}")
    repo.save()
    return draft

def get_ticket_comments(repo: Repository, ticket_id: int):
    return [c for c in repo.comments if c.ticket_id == ticket_id]


def count_comments(repo: Repository, ticket_id: int) -> int:
    return len(get_ticket_comments(repo, ticket_id))


def delete_comment(repo: Repository, comment_id: int, actor=None) -> None:
    comment = require_comment(repo, comment_id)
    if actor is not None and comment.author_id != actor.id:
        require_permission(actor.role, "user.manage")
    repo.comments.remove(comment)
    log_action(repo, "delete", "comment", comment.id, "success",
               before={"ticket_id": comment.ticket_id, "text": comment.text})
    repo.save()