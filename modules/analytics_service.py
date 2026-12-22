from collections import Counter, defaultdict
from datetime import datetime
from storage.repository import Repository


def _parse_date(s):
    if not s:
        return None
    try:
        if "T" in s:
            return datetime.fromisoformat(s)
        return datetime.fromisoformat(s + "T00:00:00")
    except ValueError:
        return None


def _in_period(timestamp, date_from, date_to):
    dt = _parse_date(timestamp)
    if dt is None:
        return False
    if date_from and dt < date_from:
        return False
    if date_to and dt > date_to:
        return False
    return True


def total_tickets(repo: Repository, date_from=None, date_to=None) -> int:
    return len([t for t in repo.tickets
                if _in_period(t.created_at, date_from, date_to)])


def tickets_by_status(repo: Repository, date_from=None, date_to=None):
    return dict(Counter(t.status for t in repo.tickets
                        if _in_period(t.created_at, date_from, date_to)))


def tickets_by_priority(repo: Repository, date_from=None, date_to=None):
    return dict(Counter(t.priority for t in repo.tickets
                        if _in_period(t.created_at, date_from, date_to)))


def tickets_by_category(repo: Repository, date_from=None, date_to=None):
    return dict(Counter(t.category for t in repo.tickets
                        if _in_period(t.created_at, date_from, date_to)))


def average_resolution_hours(repo: Repository, date_from=None, date_to=None) -> float:
    deltas = []
    for t in repo.tickets:
        if t.status in ("resolved", "closed", "archived") and t.resolved_at:
            if not _in_period(t.created_at, date_from, date_to):
                continue
            start = _parse_date(t.created_at)
            end = _parse_date(t.resolved_at)
            if start and end:
                deltas.append((end - start).total_seconds() / 3600)
    if not deltas:
        return 0.0
    return round(sum(deltas) / len(deltas), 2)


def agent_performance(repo: Repository, date_from=None, date_to=None):
    perf = defaultdict(int)
    for t in repo.tickets:
        if t.assignee_id and t.status in ("resolved", "closed", "archived"):
            if _in_period(t.created_at, date_from, date_to):
                perf[t.assignee_id] += 1
    return dict(perf)


def tickets_per_day(repo: Repository, date_from=None, date_to=None):
    counts = Counter()
    for t in repo.tickets:
        if _in_period(t.created_at, date_from, date_to):
            dt = _parse_date(t.created_at)
            if dt:
                counts[dt.date().isoformat()] += 1
    return dict(sorted(counts.items()))


def open_rate(repo: Repository, date_from=None, date_to=None) -> float:
    total = total_tickets(repo, date_from, date_to)
    if total == 0:
        return 0.0
    open_count = len([t for t in repo.tickets
                      if t.status in ("new", "in_progress")
                      and _in_period(t.created_at, date_from, date_to)])
    return round(open_count / total * 100, 2)


def analytics_report(repo: Repository, date_from=None, date_to=None):
    return {
        "total": total_tickets(repo, date_from, date_to),
        "by_status": tickets_by_status(repo, date_from, date_to),
        "by_priority": tickets_by_priority(repo, date_from, date_to),
        "by_category": tickets_by_category(repo, date_from, date_to),
        "avg_resolution_hours": average_resolution_hours(repo, date_from, date_to),
        "agent_performance": agent_performance(repo, date_from, date_to),
        "per_day": tickets_per_day(repo, date_from, date_to),
        "open_rate": open_rate(repo, date_from, date_to),
    }