from models import Ticket, VALID_PRIORITIES, now_iso
from storage.repository import Repository
from modules.helpers import require_user, require_ticket


ACTIVE_STATUSES = ("new", "in_progress", "resolved")


def _check_duplicate_title(repo, author_id: int, title: str, exclude_id: int = None):
    for t in repo.tickets:
        if exclude_id is not None and t.id == exclude_id:
            continue
        if t.author_id == author_id and t.title.lower() == title.lower() \
                and t.status not in ("closed", "archived"):
            raise ValueError("У автора уже есть активная заявка с такой темой")


def create_ticket(repo: Repository, author_id: int, title: str, description: str,
                  category: str = "general", priority: str = "medium") -> Ticket:
    require_user(repo, author_id)
    if not title or not title.strip():
        raise ValueError("Тема обязательна")
    if not description or len(description.strip()) < 5:
        raise ValueError("Описание слишком короткое")
    if priority not in VALID_PRIORITIES:
        raise ValueError(f"Недопустимый приоритет: {priority}")

    clean_title = title.strip()
    _check_duplicate_title(repo, author_id, clean_title)

    draft = Ticket(
        id=0,
        title=clean_title,
        description=description.strip(),
        author_id=author_id,
        category=category or "general",
        priority=priority,
    )
    draft.id = repo.next_id("ticket")
    repo.tickets.append(draft)
    repo.save()
    return draft


def assign_ticket(repo: Repository, ticket_id: int, agent_id: int) -> Ticket:
    """Алгоритм 1: взять заявку в работу."""
    ticket = require_ticket(repo, ticket_id)
    agent = require_user(repo, agent_id)

    if agent.role not in ("agent", "admin"):
        raise ValueError("Пользователь не является агентом")
    if ticket.status != "new":
        raise ValueError("Взять в работу можно только новую заявку")

    ticket.assignee_id = agent.id
    ticket.status = "in_progress"
    repo.save()
    return ticket


def resolve_ticket(repo: Repository, ticket_id: int, agent_id: int, resolution_text: str) -> Ticket:
    """Алгоритм 2: решить заявку."""
    ticket = require_ticket(repo, ticket_id)
    agent = require_user(repo, agent_id)

    if ticket.status != "in_progress":
        raise ValueError("Решить можно только заявку в работе")
    if agent.role != "admin" and ticket.assignee_id != agent.id:
        raise ValueError("Решить заявку может только назначенный агент или админ")
    if not resolution_text or not resolution_text.strip():
        raise ValueError("Нужен текст решения")
    if len(resolution_text) > 500:
        raise ValueError("Текст решения длиннее 500 символов")

    ticket.status = "resolved"
    ticket.resolved_at = now_iso()
    repo.save()
    return ticket


def close_ticket(repo: Repository, ticket_id: int) -> Ticket:
    ticket = require_ticket(repo, ticket_id)
    if ticket.status != "resolved":
        raise ValueError("Закрыть можно только решённую заявку")
    ticket.status = "closed"
    repo.save()
    return ticket


def archive_ticket(repo: Repository, ticket_id: int) -> Ticket:
    ticket = require_ticket(repo, ticket_id)
    if ticket.status != "closed":
        raise ValueError("Архивировать можно только закрытую заявку")
    ticket.status = "archived"
    repo.save()
    return ticket


def update_ticket(repo: Repository, ticket_id: int, *, title=None, description=None,
                  category=None, priority=None) -> Ticket:
    ticket = require_ticket(repo, ticket_id)
    if ticket.status in ("closed", "archived"):
        raise ValueError("Нельзя редактировать закрытую или архивную заявку")

    new_title = title.strip() if title is not None else ticket.title
    new_desc = description.strip() if description is not None else ticket.description
    new_category = category.strip() if category is not None else ticket.category
    new_priority = priority if priority is not None else ticket.priority

    if not new_title:
        raise ValueError("Тема не может быть пустой")
    if len(new_desc) < 5:
        raise ValueError("Описание слишком короткое")
    if not new_category:
        raise ValueError("Категория не может быть пустой")
    if new_priority not in VALID_PRIORITIES:
        raise ValueError(f"Недопустимый приоритет: {new_priority}")

    _check_duplicate_title(repo, ticket.author_id, new_title, exclude_id=ticket.id)

    ticket.title = new_title
    ticket.description = new_desc
    ticket.category = new_category
    ticket.priority = new_priority
    repo.save()
    return ticket


def search_tickets(repo: Repository, status: str = None, category: str = None,
                   priority: str = None, query: str = None):
    result = list(repo.tickets)
    if status:
        result = [t for t in result if t.status == status]
    if category:
        result = [t for t in result if t.category == category]
    if priority:
        result = [t for t in result if t.priority == priority]
    if query:
        q = query.lower()
        result = [t for t in result if q in t.title.lower() or q in t.description.lower()]
    return result