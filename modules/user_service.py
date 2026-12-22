from models import User
from storage.repository import Repository


def register_user(repo: Repository, name: str, email: str, role: str = "client") -> User:
    if not name or not name.strip():
        raise ValueError("Имя обязательно")
    if not email or "@" not in email:
        raise ValueError("Email некорректен")
    if any(u.email.lower() == email.lower() for u in repo.users):
        raise ValueError("Пользователь с таким email уже существует")
    user = User(id=repo.next_id("user"), name=name.strip(), email=email.strip(), role=role)
    repo.users.append(user)
    repo.save()
    return user


def get_user(repo: Repository, user_id: int) -> User:
    for u in repo.users:
        if u.id == user_id:
            return u
    raise ValueError(f"Пользователь {user_id} не найден")


def list_agents(repo: Repository):
    return [u for u in repo.users if u.role in ("agent", "admin")]