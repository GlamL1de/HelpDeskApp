import json
import os
import threading
from pathlib import Path
from typing import List

from models import User, Ticket, Comment, ActionLog, Notification

DATA_PATH = Path(__file__).parent / "data.json"
_LOCK = threading.RLock()

class Repository:
    def __init__(self, path: Path = DATA_PATH):
        self.path = Path(path)
        self.users: List[User] = []
        self.tickets: List[Ticket] = []
        self.comments: List[Comment] = []
        self.actions: List[ActionLog] = []
        self.notifications: List[Notification] = []
        self._next = {"user": 1, "ticket": 1, "comment": 1,
                      "action": 1, "notification": 1}
        self._next = {"user": 1, "ticket": 1, "comment": 1,
                      "action": 1, "notification": 1}
        self._loaded_version = 0
        self.load()

    def load(self):
        self.load_error = None
        if not self.path.exists():
            self._loaded_version = 0
            return
        try:
            raw = json.loads(self.path.read_text(encoding="utf-8"))
            self.users = [User.from_dict(x) for x in raw.get("users", [])]
            self.tickets = [Ticket.from_dict(x) for x in raw.get("tickets", [])]
            self.comments = [Comment.from_dict(x) for x in raw.get("comments", [])]
            self.actions = [ActionLog.from_dict(x) for x in raw.get("actions", [])]
            self.notifications = [Notification.from_dict(x)
                                  for x in raw.get("notifications", [])]
            self._next = raw.get("next", {"user": 1, "ticket": 1, "comment": 1,
                                          "action": 1, "notification": 1})
            for k in ("user", "ticket", "comment", "action", "notification"):
                self._next.setdefault(k, 1)
            self._loaded_version = raw.get("version", 0)
        except (OSError, json.JSONDecodeError, KeyError, TypeError, ValueError) as exc:
            self.users, self.tickets, self.comments = [], [], []
            self.actions, self.notifications = [], []
            self._next = {"user": 1, "ticket": 1, "comment": 1,
                          "action": 1, "notification": 1}
            self._loaded_version = 0
            self.load_error = str(exc)

    def save(self):
        with _LOCK:
            if self.path.exists():
                try:
                    raw = json.loads(self.path.read_text(encoding="utf-8"))
                    disk_version = raw.get("version", 0)
                except (OSError, json.JSONDecodeError):
                    disk_version = 0
                if disk_version != self._loaded_version:
                    raise ValueError(
                        "Данные были изменены другим пользователем. "
                        "Обновите страницу, чтобы получить актуальное состояние."
                    )

            self._loaded_version += 1
            raw = {
                "version": self._loaded_version,
                "users": [u.to_dict() for u in self.users],
                "tickets": [t.to_dict() for t in self.tickets],
                "comments": [c.to_dict() for c in self.comments],
                "actions": [a.to_dict() for a in self.actions],
                "notifications": [n.to_dict() for n in self.notifications],
                "next": self._next,
            }
            tmp = self.path.with_suffix(".tmp")
            tmp.write_text(json.dumps(raw, ensure_ascii=False, indent=2),
                           encoding="utf-8")
            os.replace(tmp, self.path)

    def next_id(self, kind: str) -> int:
        val = self._next[kind]
        self._next[kind] += 1
        return val