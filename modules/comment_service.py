from models import Comment
from storage.repository import Repository


def add_comment(repo: Repository, ticket_id: int, author_id: int, text: str) -> Comment:
    ticket = next((t for t in repo.tickets if t.id == ticket_id), None)
    author = next((u for u in repo.users if u.id == author_id), None)

    if ticket is None:
        raise ValueError("Заявка не найдена")
    if author is None:
        raise ValueError("Автор не найден")
    if ticket.status == "closed":
        raise ValueError("Нельзя комментировать закрытую заявку")

    comment = Comment(
        id=repo.next_id("comment"),
        ticket_id=ticket_id,
        author_id=author_id,
        text=text.strip(),
    )
    repo.comments.append(comment)
    repo.save()
    return comment


def get_ticket_comments(repo: Repository, ticket_id: int):
    return [c for c in repo.comments if c.ticket_id == ticket_id]


def count_comments(repo: Repository, ticket_id: int) -> int:
    return len(get_ticket_comments(repo, ticket_id))