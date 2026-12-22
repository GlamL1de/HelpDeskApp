"""Генерация 30+ заявок для демонстрации поиска, фильтрации, аналитики."""
import random
from modules.user_service import register_account
from datetime import datetime, timedelta
from pathlib import Path
from storage.repository import Repository
from modules.user_service import register_user
from modules.ticket_service import (
    create_ticket, assign_ticket, resolve_ticket, close_ticket
)

CATEGORIES = ["hardware", "software", "network", "access", "other"]
TITLES = [
    "Не работает принтер", "Медленный интернет", "Не открывается почта",
    "Забыл пароль", "Не печатает сканер", "Сбой 1С", "Пропал Wi-Fi",
    "Не запускается Excel", "Тормозит компьютер", "Не приходит письмо",
]
DESCRIPTIONS = [
    "Описание проблемы, требуется помощь специалиста",
    "Проблема повторяется уже несколько дней",
    "После обновления перестало работать",
    "Ошибка появляется при запуске",
    "Нужно срочное решение вопроса",
]


def seed(path="storage/seed_data.json", count=35):
    p = Path(path)
    if p.exists():
        p.unlink()
    repo = Repository(p)

    client = register_account(repo, "client", "client123",
                              "Клиент", "client@example.com", "client")
    agent1 = register_account(repo, "agent1", "agent123",
                              "Агент 1", "agent1@example.com", "agent")
    agent2 = register_account(repo, "agent2", "agent123",
                              "Агент 2", "agent2@example.com", "agent")
    admin = register_account(repo, "admin", "admin123",
                             "Админ", "admin@example.com", "admin")

    base_date = datetime.now() - timedelta(days=30)

    for i in range(count):
        title = f"{random.choice(TITLES)} #{i + 1}"
        desc = random.choice(DESCRIPTIONS)
        cat = random.choice(CATEGORIES)
        pri = random.choice(["low", "medium", "high"])
        t = create_ticket(repo, client.id, title, desc, cat, pri)

        # Сдвигаем created_at назад
        created = base_date + timedelta(days=random.randint(0, 29),
                                        hours=random.randint(0, 23))
        t.created_at = created.isoformat(timespec="seconds")

        # Примерно 70% заявок уходят в работу
        if random.random() < 0.7:
            agent = random.choice([agent1, agent2])
            assign_ticket(repo, t.id, agent.id)
            # Примерно 60% решаются
            if random.random() < 0.6:
                resolve_ticket(repo, t.id, agent.id, "Проблема решена")
                t.resolved_at = (created + timedelta(
                    hours=random.randint(1, 48))).isoformat(timespec="seconds")
                if random.random() < 0.5:
                    close_ticket(repo, t.id)

    repo.save()
    print(f"Создано {count} заявок в {path}")


if __name__ == "__main__":
    seed()