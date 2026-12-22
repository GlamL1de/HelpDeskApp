from collections import Counter
from storage.repository import Repository


def status_summary(repo: Repository):
    return dict(Counter(t.status for t in repo.tickets))


def priority_summary(repo: Repository):
    return dict(Counter(t.priority for t in repo.tickets))


def agent_load(repo: Repository):
    load = Counter(t.assignee_id for t in repo.tickets if t.assignee_id is not None)
    return dict(load)


def build_queue(repo: Repository, priority: str = None):
    """Второй вспомогательный алгоритм: очередь заявок с обработкой пустых коллекций."""
    if priority and priority not in ("low", "medium", "high"):
        raise ValueError("Некорректный приоритет")
    tickets = repo.tickets
    if not tickets:
        return []
    order = {"high": 0, "medium": 1, "low": 2}
    filtered = [t for t in tickets if (priority is None or t.priority == priority)]
    return sorted(filtered, key=lambda t: (order[t.priority], t.id))