from modules.audit_service import log_action
from models import Comment
from storage.repository import Repository
from modules.helpers import require_user, require_ticket, require_comment


def add_comment(repo: Repository, ticket_id: int, author_id: int, text: str) -> Comment:
    ticket = require_ticket(repo, ticket_id)
    require_user(repo, author_id)

    if ticket.status in ("closed", "archived"):
        raise ValueError("Нельзя комментировать закрытую или архивную заявку")
    if not text or not text.strip():
        raise ValueError("Текст комментария не может быть пустым")
    if len(text.strip()) > 500:
        raise ValueError("Комментарий длиннее 500 символов")

    draft = Comment(id=0, ticket_id=ticket_id, author_id=author_id, text=text.strip())
    draft.id = repo.next_id("comment")
    repo.comments.append(draft)
    log_action(repo, "create", "comment", draft.id, "success",
               user_id=author_id, after={"ticket_id": ticket_id, "text": draft.text})
    repo.save()
    return draft


def get_ticket_comments(repo: Repository, ticket_id: int):
    return [c for c in repo.comments if c.ticket_id == ticket_id]


def count_comments(repo: Repository, ticket_id: int) -> int:
    return len(get_ticket_comments(repo, ticket_id))


def delete_comment(repo: Repository, comment_id: int) -> None:
    comment = require_comment(repo, comment_id)
    repo.comments.remove(comment)
    log_action(repo, "delete", "comment", comment.id, "success",
               before={"ticket_id": comment.ticket_id, "text": comment.text})
    repo.save()