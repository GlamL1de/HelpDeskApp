from models import User
from storage.repository import Repository
from modules.helpers import require_user
from modules.audit_service import log_action
from modules.auth_service import hash_password, verify_password
from modules.rbac import require_permission


VALID_ROLES = ("client", "agent", "admin")


def register_user(repo: Repository, name: str, email: str, role: str = "client",
                  password: str = None, username: str = None, actor: str = None) -> User:
    if not name or not name.strip():
        raise ValueError("Имя обязательно")
    if not email or "@" not in email:
        raise ValueError("Email некорректен")
    if role not in VALID_ROLES:
        raise ValueError(f"Недопустимая роль: {role}")
    if any(u.email.lower() == email.lower() for u in repo.users):
        raise ValueError("Пользователь с таким email уже существует")

    username_clean = None
    password_hash = None
    if password is not None:
        username_clean = (username or email).strip().lower()
        if not username_clean:
            raise ValueError("Логин обязателен")
        if any(u.username and u.username.lower() == username_clean for u in repo.users):
            raise ValueError("Логин уже занят")
        password_hash = hash_password(password)

    draft = User(
        id=0, name=name.strip(), email=email.strip(), role=role,
        username=username_clean, password_hash=password_hash,
    )
    draft.id = repo.next_id("user")
    repo.users.append(draft)
    after = {"id": draft.id, "name": draft.name, "email": draft.email, "role": draft.role}
    log_action(repo, "create", "user", draft.id, "success", user_id=actor.id if actor else draft.id, after=after)
    repo.save()
    return draft


def register_account(repo: Repository, username: str, password: str,
                     name: str, email: str, role: str = "client", actor: str = None) -> User:
    """Регистрация с логином и паролем."""
    if not username or not username.strip():
        raise ValueError("Логин обязателен")
    if not password or len(password) < 6:
        raise ValueError("Пароль минимум 6 символов")
    return register_user(repo, name, email, role,
                         password=password, username=username, actor=actor)


def authenticate(repo: Repository, username: str, password: str) -> User:
    if not username or not password:
        raise ValueError("Введите логин и пароль")
    u = next((u for u in repo.users
              if u.username and u.username.lower() == username.strip().lower()), None)
    if u is None or not u.password_hash:
        raise ValueError("Неверный логин или пароль")
    if not verify_password(password, u.password_hash):
        raise ValueError("Неверный логин или пароль")
    if u.is_blocked:
        raise ValueError("Учётная запись заблокирована")
    log_action(repo, "login", "user", u.id, "success", user_id=u.id)
    repo.save()
    return u


def get_user(repo: Repository, user_id: int) -> User:
    return require_user(repo, user_id)


def list_users(repo: Repository):
    return list(repo.users)


def list_agents(repo: Repository):
    return [u for u in repo.users if u.role in ("agent", "admin")]


def list_users_filtered(repo: Repository, query: str = None,
                        role: str = None, blocked=None):
    items = list(repo.users)
    if query:
        q = query.lower()
        items = [u for u in items
                 if q in u.name.lower()
                 or q in u.email.lower()
                 or (u.username and q in u.username.lower())]
    if role:
        items = [u for u in items if u.role == role]
    if blocked is not None:
        items = [u for u in items if u.is_blocked == blocked]
    return items


def _active_admins(repo: Repository):
    return [u for u in repo.users if u.role == "admin" and not u.is_blocked]


def update_user(repo: Repository, user_id: int, *, name=None, email=None,
                role=None, actor=None) -> User:
    user = require_user(repo, user_id)
    if actor is not None and user.id != actor.id:
        require_permission(actor.role, "user.manage")
    elif actor is not None and user.id == actor.id:
        require_permission(actor.role, "user.edit_own")
    if role is not None:
        if actor is not None:
            require_permission(actor.role, "user.change_role")
        if user.role == "admin" and role != "admin" and not user.is_blocked:
            others = [u for u in _active_admins(repo) if u.id != user.id]
            if not others:
                raise ValueError("Нельзя изменить роль последнего администратора")

    new_name = name.strip() if name is not None else user.name
    new_email = email.strip() if email is not None else user.email
    new_role = role if role is not None else user.role

    if not new_name:
        raise ValueError("Имя обязательно")
    if "@" not in new_email:
        raise ValueError("Email некорректен")
    if new_role not in VALID_ROLES:
        raise ValueError(f"Недопустимая роль: {new_role}")
    if any(u.id != user.id and u.email.lower() == new_email.lower() for u in repo.users):
        raise ValueError("Email уже используется")

    before = {"name": user.name, "email": user.email, "role": user.role}
    user.name = new_name
    user.email = new_email
    user.role = new_role
    after = {"name": user.name, "email": user.email, "role": user.role}
    log_action(repo, "update", "user", user.id, "success",
               user_id=actor.id if actor else None, before=before, after=after)
    repo.save()
    return user


def change_role(repo: Repository, user_id: int, new_role: str, *, actor=None) -> User:
    if new_role not in VALID_ROLES:
        raise ValueError(f"Недопустимая роль: {new_role}")
    return update_user(repo, user_id, role=new_role, actor=actor)


def block_user(repo: Repository, user_id: int, *, actor=None) -> User:
    if actor is not None:
        require_permission(actor.role, "user.block")
    user = require_user(repo, user_id)
    if user.is_blocked:
        return user
    if user.role == "admin":
        others = [u for u in _active_admins(repo) if u.id != user.id]
        if not others:
            raise ValueError("Нельзя заблокировать последнего активного администратора")
    user.is_blocked = True
    log_action(repo, "block", "user", user.id, "success",
               user_id=actor.id if actor else None,
               before={"is_blocked": False}, after={"is_blocked": True})
    repo.save()
    return user


def unblock_user(repo: Repository, user_id: int, *, actor=None) -> User:
    if actor is not None:
        require_permission(actor.role, "user.block")
    user = require_user(repo, user_id)
    if not user.is_blocked:
        return user
    user.is_blocked = False
    log_action(repo, "unblock", "user", user.id, "success",
               user_id=actor.id if actor else None,
               before={"is_blocked": True}, after={"is_blocked": False})
    repo.save()
    return user


def change_password(repo: Repository, user_id: int, old_password: str,
                    new_password: str) -> User:
    user = require_user(repo, user_id)
    if not user.password_hash:
        raise ValueError("У пользователя нет пароля")
    if not verify_password(old_password, user.password_hash):
        raise ValueError("Неверный старый пароль")
    if not new_password or len(new_password) < 6:
        raise ValueError("Новый пароль минимум 6 символов")
    user.password_hash = hash_password(new_password)
    log_action(repo, "change_password", "user", user.id, "success",
               user_id=user.id)
    repo.save()
    return user


def delete_user(repo: Repository, user_id: int, *, actor=None) -> None:
    if actor is not None:
        require_permission(actor.role, "user.manage")
    user = require_user(repo, user_id)
    if user.role == "admin" and not user.is_blocked:
        others = [u for u in _active_admins(repo) if u.id != user.id]
        if not others:
            raise ValueError("Нельзя удалить последнего активного администратора")
    if any(t.author_id == user_id or t.assignee_id == user_id for t in repo.tickets):
        raise ValueError("Нельзя удалить пользователя: у него есть заявки")
    if any(c.author_id == user_id for c in repo.comments):
        raise ValueError("Нельзя удалить пользователя: у него есть комментарии")
    log_action(repo, "delete", "user", user.id, "success",
               user_id=actor.id if actor else None,
               before={"name": user.name, "email": user.email, "role": user.role})
    repo.users.remove(user)
    repo.save()


def user_statistics(repo: Repository):
    from collections import Counter
    return {
        "total": len(repo.users),
        "by_role": dict(Counter(u.role for u in repo.users)),
        "blocked": sum(1 for u in repo.users if u.is_blocked),
        "active_admins": len(_active_admins(repo)),
        "with_password": sum(1 for u in repo.users if u.password_hash),
    }