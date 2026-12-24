from models import Ticket, VALID_PRIORITIES, now_iso
from storage.repository import Repository
from modules.helpers import require_user, require_ticket, ticket_available_to
from modules.audit_service import log_action
from modules.notification_service import create_notification
from modules.rbac import require_permission


SORT_FIELDS = {
    "id": lambda t: t.id,
    "title": lambda t: t.title.lower(),
    "priority": lambda t: {"low": 0, "medium": 1, "high": 2}[t.priority],
    "status": lambda t: t.status,
    "created_at": lambda t: t.created_at,
    "resolved_at": lambda t: t.resolved_at or "",
}


def _filter_for_viewer(tickets, viewer):
    if viewer is None or viewer.role == "admin":
        return tickets
    if viewer.role == "client":
        return [t for t in tickets if t.author_id == viewer.id]
    if viewer.role == "agent":
        return [t for t in tickets
                if t.assignee_id == viewer.id
                or t.author_id == viewer.id
                or (t.status == "new" and t.assignee_id is None)]
    return tickets


def _check_duplicate_title(repo, author_id: int, title: str, exclude_id: int = None):
    for t in repo.tickets:
        if exclude_id is not None and t.id == exclude_id:
            continue
        if t.author_id == author_id and t.title.lower() == title.lower() \
                and t.status not in ("closed", "archived"):
            raise ValueError("У автора уже есть активная заявка с такой темой")


def create_ticket(repo: Repository, author_id: int, title: str, description: str,
                  category: str = "general", priority: str = "medium",
                  actor=None) -> Ticket:
    if actor is not None:
        require_permission(actor.role, "ticket.create")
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
        id=0, title=clean_title, description=description.strip(),
        author_id=author_id, category=category or "general", priority=priority,
    )
    draft.id = repo.next_id("ticket")
    repo.tickets.append(draft)
    log_action(repo, "create", "ticket", draft.id, "success",
               user_id=actor.id if actor else author_id, after=draft.to_dict())
    repo.save()
    return draft


def assign_ticket(repo: Repository, ticket_id: int, agent_id: int,
                  actor=None) -> Ticket:
    if actor is not None:
        require_permission(actor.role, "ticket.assign")
    try:
        ticket = require_ticket(repo, ticket_id)
        agent = require_user(repo, agent_id)
        if agent.role not in ("agent", "admin"):
            raise ValueError("Пользователь не является агентом")
        if agent.is_blocked:
            raise ValueError("Агент заблокирован")
        if ticket.status != "new":
            raise ValueError("Взять в работу можно только новую заявку")
        before = {"status": ticket.status, "assignee_id": ticket.assignee_id}
        ticket.assignee_id = agent.id
        ticket.status = "in_progress"
        log_action(repo, "assign", "ticket", ticket.id, "success",
               user_id=actor.id if actor else agent_id, before=before,
                   after={"status": ticket.status, "assignee_id": ticket.assignee_id})
        create_notification(repo, agent.id, "ticket_assigned",
                            f"Вам назначена заявка #{ticket.id}: {ticket.title}")
        repo.save()
        return ticket
    except ValueError as e:
        log_action(repo, "assign", "ticket", ticket_id, f"error: {e}", user_id=actor.id if actor else agent_id)
        repo.save()
        raise


def resolve_ticket(repo: Repository, ticket_id: int, agent_id: int,
                   resolution_text: str, actor=None) -> Ticket:
    if actor is not None:
        require_permission(actor.role, "ticket.resolve")
    try:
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
        before = {"status": ticket.status, "resolved_at": ticket.resolved_at}
        ticket.status = "resolved"
        ticket.resolved_at = now_iso()
        ticket.resolution_text = resolution_text.strip()
        log_action(repo, "resolve", "ticket", ticket.id, "success",
               user_id=actor.id if actor else agent_id,
               before=before,
               after={"status": ticket.status,
                      "resolved_at": ticket.resolved_at,
                      "resolution_text": ticket.resolution_text})
        if ticket.author_id != agent.id:
            create_notification(repo, ticket.author_id, "ticket_resolved",
                                f"Заявка #{ticket.id} решена")
        repo.save()
        return ticket
    except ValueError as e:
        log_action(repo, "resolve", "ticket", ticket_id, f"error: {e}", user_id=actor.id if actor else agent_id)
        repo.save()
        raise


def close_ticket(repo: Repository, ticket_id: int, actor=None) -> Ticket:
    ticket = require_ticket(repo, ticket_id)
    if actor is not None:
        require_permission(actor.role, "ticket.close")
        if not ticket_available_to(ticket, actor):
            raise PermissionError("Нет доступа к заявке")
    if ticket.status != "resolved":
        raise ValueError("Закрыть можно только решённую заявку")
    before = {"status": ticket.status}
    ticket.status = "closed"
    log_action(repo, "close", "ticket", ticket.id, "success",
               user_id=actor.id if actor else None, before=before,
               after={"status": ticket.status})
    if ticket.author_id != (actor.id if actor else None):
        create_notification(repo, ticket.author_id, "ticket_closed",
                            f"Заявка #{ticket.id} закрыта")
    repo.save()
    return ticket

def archive_ticket(repo: Repository, ticket_id: int, actor=None) -> Ticket:
    if actor is not None:
        require_permission(actor.role, "ticket.archive")
    ticket = require_ticket(repo, ticket_id)
    if ticket.status == "archived":
        raise ValueError("Заявка уже в архиве")
    if ticket.status != "closed":
        raise ValueError("Архивировать можно только закрытую заявку")
    before = {"status": ticket.status, "archived_at": ticket.archived_at}
    ticket.status = "archived"
    ticket.archived_at = now_iso()
    log_action(repo, "archive", "ticket", ticket.id, "success",
               user_id=actor.id if actor else None,
               before=before,
               after={"status": ticket.status, "archived_at": ticket.archived_at})
    repo.save()
    return ticket


def restore_ticket(repo: Repository, ticket_id: int, actor=None) -> Ticket:
    if actor is not None:
        require_permission(actor.role, "ticket.restore")
    ticket = require_ticket(repo, ticket_id)
    if ticket.status != "archived":
        raise ValueError("Заявка не в архиве")
    if not any(u.id == ticket.author_id for u in repo.users):
        raise ValueError("Нельзя восстановить: автор заявки не найден")
    before = {"status": ticket.status, "archived_at": ticket.archived_at}
    ticket.status = "closed"
    ticket.archived_at = None
    log_action(repo, "restore", "ticket", ticket.id, "success",
               user_id=actor.id if actor else None,
               before=before,
               after={"status": ticket.status, "archived_at": ticket.archived_at})
    repo.save()
    return ticket


def update_ticket(repo: Repository, ticket_id: int, *, title=None, description=None,
                  category=None, priority=None, actor=None) -> Ticket:
    ticket = require_ticket(repo, ticket_id)
    if actor is not None:
        if not ticket_available_to(ticket, actor):
            raise PermissionError("Нет доступа к заявке")
        if ticket.author_id == actor.id:
            require_permission(actor.role, "ticket.update_own")
        else:
            require_permission(actor.role, "ticket.update_any")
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

    before = {"title": ticket.title, "description": ticket.description,
              "category": ticket.category, "priority": ticket.priority}
    ticket.title = new_title
    ticket.description = new_desc
    ticket.category = new_category
    ticket.priority = new_priority
    after = {"title": ticket.title, "description": ticket.description,
             "category": ticket.category, "priority": ticket.priority}
    log_action(repo, "update", "ticket", ticket.id, "success",
               user_id=actor.id if actor else None, before=before, after=after)
    repo.save()
    return ticket


def search_tickets(repo: Repository, status=None, category=None, priority=None,
                   author_id=None, assignee_id=None, query=None, date_from=None, 
                   date_to=None,sort_by=None, sort_order="asc", viewer=None, 
                   include_archived=False):
    result = list(repo.tickets)
    if not include_archived and status != "archived":
        result = [t for t in result if t.status != "archived"]
    if viewer is not None:
        result = _filter_for_viewer(result, viewer)
    if status:
        result = [t for t in result if t.status == status]
    if category:
        result = [t for t in result if t.category == category]
    if priority:
        result = [t for t in result if t.priority == priority]
    if author_id is not None:
        result = [t for t in result if t.author_id == author_id]
    if assignee_id is not None:
        result = [t for t in result if t.assignee_id == assignee_id]
    if query:
        q = query.lower()
        result = [t for t in result
                  if q in t.title.lower()
                  or q in t.description.lower()
                  or q in (t.category or "").lower()]
    if date_from:
        result = [t for t in result if t.created_at >= date_from]
    if date_to:
        result = [t for t in result if t.created_at <= date_to]
    if sort_by and sort_by in SORT_FIELDS:
        reverse = (sort_order or "asc").lower() == "desc"
        result.sort(key=SORT_FIELDS[sort_by], reverse=reverse)
    return result