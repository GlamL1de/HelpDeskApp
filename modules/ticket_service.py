from datetime import datetime
from models import Ticket, now_iso
from storage.repository import Repository


def create_ticket(repo: Repository, author_id: int, title: str, description: str,
                  category: str = "general", priority: str = "medium") -> Ticket:
    if not any(u.id == author_id for u in repo.users):
        raise ValueError("Автор не найден")
    if not title or not title.strip():
        raise ValueError("Тема обязательна")
    if not description or len(description.strip()) < 5:
        raise ValueError("Описание слишком короткое")
    t = Ticket(
        id=repo.next_id("ticket"),
        title=title.strip(),
        description=description.strip(),
        author_id=author_id,
        category=category,
        priority=priority,
    )
    repo.tickets.append(t)
    repo.save()
    return t


def assign_ticket(repo: Repository, ticket_id: int, agent_id: int) -> Ticket:
    """Алгоритм 1: взять заявку в работу."""
    ticket = next((t for t in repo.tickets if t.id == ticket_id), None)
    agent = next((u for u in repo.users if u.id == agent_id), None)

    if ticket is None:
        raise ValueError("Заявка не найдена")
    if agent is None:
        raise ValueError("Агент не найден")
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
    ticket = next((t for t in repo.tickets if t.id == ticket_id), None)
    agent = next((u for u in repo.users if u.id == agent_id), None)

    if ticket is None:
        raise ValueError("Заявка не найдена")
    if agent is None:
        raise ValueError("Пользователь не найден")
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
    ticket = next((t for t in repo.tickets if t.id == ticket_id), None)
    if ticket is None:
        raise ValueError("Заявка не найдена")
    if ticket.status != "resolved":
        raise ValueError("Закрыть можно только решённую заявку")
    ticket.status = "closed"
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