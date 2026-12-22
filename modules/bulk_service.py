from modules.ticket_service import (
    assign_ticket, close_ticket, update_ticket, require_ticket,
)
from modules.audit_service import log_action
from modules.rbac import require_permission


def _run_bulk(repo, ticket_ids, action_name, fn, actor=None):
    ok, failed = [], []
    for tid in ticket_ids:
        try:
            fn(tid)
            ok.append(tid)
        except (ValueError, PermissionError) as e:
            failed.append({"id": tid, "error": str(e)})
    log_action(repo, f"bulk_{action_name}", "ticket", None,
               f"ok {len(ok)}, failed {len(failed)}",
               user_id=actor.id if actor else None,
               after={"ids": list(ticket_ids), "ok": len(ok), "failed": len(failed)})
    repo.save()
    return {"ok": ok, "failed": failed}


def bulk_assign_tickets(repo, ticket_ids, agent_id, actor=None):
    if actor is not None:
        require_permission(actor.role, "ticket.assign")
    return _run_bulk(
        repo, ticket_ids, "assign",
        lambda tid: assign_ticket(repo, tid, agent_id, actor=actor),
        actor=actor,
    )


def bulk_close_tickets(repo, ticket_ids, actor=None):
    if actor is not None:
        require_permission(actor.role, "ticket.close")
    return _run_bulk(
        repo, ticket_ids, "close",
        lambda tid: close_ticket(repo, tid, actor=actor),
        actor=actor,
    )


def bulk_change_priority(repo, ticket_ids, new_priority, actor=None):
    if actor is not None:
        require_permission(actor.role, "ticket.update_any")
    return _run_bulk(
        repo, ticket_ids, "priority",
        lambda tid: update_ticket(repo, tid, priority=new_priority, actor=actor),
        actor=actor,
    )