from dataclasses import dataclass, field
from datetime import datetime
from typing import Optional

VALID_ROLES = {"client", "agent", "admin"}
VALID_STATUSES = {"new", "in_progress", "resolved", "closed", "archived"}
VALID_PRIORITIES = {"low", "medium", "high"}


def now_iso() -> str:
    return datetime.now().isoformat(timespec="seconds")


@dataclass
class User:
    id: int
    name: str
    email: str
    role: str = "client"
    username: Optional[str] = None
    password_hash: Optional[str] = None
    is_blocked: bool = False

    def __post_init__(self):
        if not self.name or not self.name.strip():
            raise ValueError("Имя пользователя не может быть пустым")
        if "@" not in self.email or "." not in self.email:
            raise ValueError("Некорректный email")
        if self.role not in VALID_ROLES:
            raise ValueError(f"Недопустимая роль: {self.role}")
        if (self.username is None) != (self.password_hash is None):
            raise ValueError("username и password_hash должны быть заданы вместе")

    def to_dict(self):
        return {
            "id": self.id, "name": self.name, "email": self.email,
            "role": self.role, "username": self.username,
            "password_hash": self.password_hash, "is_blocked": self.is_blocked,
        }

    @classmethod
    def from_dict(cls, d):
        return cls(
            id=d["id"], name=d["name"], email=d["email"],
            role=d.get("role", "client"),
            username=d.get("username"),
            password_hash=d.get("password_hash"),
            is_blocked=d.get("is_blocked", False),
        )


@dataclass
class Ticket:
    id: int
    title: str
    description: str
    author_id: int
    category: str = "general"
    priority: str = "medium"
    status: str = "new"
    assignee_id: Optional[int] = None
    created_at: str = field(default_factory=now_iso)
    resolved_at: Optional[str] = None

    def __post_init__(self):
        if not self.title or not self.title.strip():
            raise ValueError("Тема заявки не может быть пустой")
        if not self.description or not self.description.strip():
            raise ValueError("Описание заявки не может быть пустым")
        if self.priority not in VALID_PRIORITIES:
            raise ValueError(f"Недопустимый приоритет: {self.priority}")
        if self.status not in VALID_STATUSES:
            raise ValueError(f"Недопустимый статус: {self.status}")

    def to_dict(self):
        return self.__dict__.copy()

    @classmethod
    def from_dict(cls, d):
        return cls(**d)


@dataclass
class Comment:
    id: int
    ticket_id: int
    author_id: int
    text: str
    created_at: str = field(default_factory=now_iso)

    def __post_init__(self):
        if not self.text or not self.text.strip():
            raise ValueError("Текст комментария не может быть пустым")
        if len(self.text) > 500:
            raise ValueError("Комментарий длиннее 500 символов")

    def to_dict(self):
        return self.__dict__.copy()

    @classmethod
    def from_dict(cls, d):
        return cls(**d)


@dataclass
class ActionLog:
    id: int
    timestamp: str
    action_type: str
    entity_type: str
    entity_id: Optional[int]
    result: str
    user_id: Optional[int] = None
    before: Optional[dict] = None
    after: Optional[dict] = None

    def to_dict(self):
        return self.__dict__.copy()

    @classmethod
    def from_dict(cls, d):
        return cls(**d)


@dataclass
class Notification:
    id: int
    user_id: int
    event_type: str
    message: str
    created_at: str = field(default_factory=now_iso)
    is_read: bool = False

    def to_dict(self):
        return self.__dict__.copy()

    @classmethod
    def from_dict(cls, d):
        return cls(**d)