PERMISSIONS = {
    "client": {
        "ticket.create", "ticket.read_own", "ticket.update_own",
        "ticket.comment", "user.edit_own", "user.password_own",
        "notifications.own", "export.tickets_own",
    },
    "agent": {
        "ticket.create", "ticket.read_own", "ticket.read_assigned",
        "ticket.assign", "ticket.resolve", "ticket.close",
        "ticket.update_any", "ticket.comment",
        "user.edit_own", "user.password_own",
        "notifications.own", "export.tickets_assigned",
        "analytics.view",
    },
    "admin": {
        "ticket.create", "ticket.read_own", "ticket.read_all",
        "ticket.assign", "ticket.resolve", "ticket.close", "ticket.archive",
        "ticket.restore", "ticket.update_any", "ticket.comment",
        "user.manage", "user.block", "user.change_role", "user.read_all",
        "user.edit_own", "user.password_own",
        "notifications.own", "export.tickets_all",
        "analytics.view", "journal.view",
    },
}


def has_permission(role: str, permission: str) -> bool:
    return permission in PERMISSIONS.get(role, set())


def require_permission(role: str, permission: str) -> None:
    if not has_permission(role, permission):
        raise PermissionError(f"Роль '{role}' не имеет права '{permission}'")