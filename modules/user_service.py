from models import User
from storage.repository import Repository
from modules.helpers import require_user


VALID_ROLES = ("client", "agent", "admin")


def register_user(repo: Repository, name: str, email: str, role: str = "client") -> User:
    if not name or not name.strip():
        raise ValueError("Имя обязательно")
    if not email or "@" not in email:
        raise ValueError("Email некорректен")
    if role not in VALID_ROLES:
        raise ValueError(f"Недопустимая роль: {role}")
    if any(u.email.lower() == email.lower() for u in repo.users):
        raise ValueError("Пользователь с таким email уже существует")

    draft = User(id=0, name=name.strip(), email=email.strip(), role=role)
    draft.id = repo.next_id("user")
    repo.users.append(draft)
    repo.save()
    return draft


def get_user(repo: Repository, user_id: int) -> User:
    return require_user(repo, user_id)


def list_users(repo: Repository):
    return list(repo.users)


def list_agents(repo: Repository):
    return [u for u in repo.users if u.role in ("agent", "admin")]


def update_user(repo: Repository, user_id: int, *, name=None, email=None, role=None) -> User:
    user = require_user(repo, user_id)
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

    user.name = new_name
    user.email = new_email
    user.role = new_role
    repo.save()
    return user


def delete_user(repo: Repository, user_id: int) -> None:
    user = require_user(repo, user_id)
    if any(t.author_id == user_id or t.assignee_id == user_id for t in repo.tickets):
        raise ValueError("Нельзя удалить пользователя: у него есть заявки")
    if any(c.author_id == user_id for c in repo.comments):
        raise ValueError("Нельзя удалить пользователя: у него есть комментарии")
    repo.users.remove(user)
    repo.save()