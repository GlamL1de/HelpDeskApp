from pathlib import Path
from storage.repository import Repository
from modules.user_service import register_user
from modules.ticket_service import (
    create_ticket, assign_ticket, resolve_ticket, close_ticket, search_tickets
)
from modules.comment_service import add_comment, get_ticket_comments
from modules.report_service import status_summary, build_queue


def run_demo(path="storage/demo_data.json"):
    demo_path = Path(path)
    if demo_path.exists():
        demo_path.unlink()
    repo = Repository(demo_path)

    print("=== Сценарий 1: полный жизненный цикл ===")
    client = register_user(repo, "Иван", "ivan@example.com", "client")
    agent = register_user(repo, "Анна", "anna@example.com", "agent")

    ticket = create_ticket(repo, client.id, "Не работает принтер", "Принтер не печатает документы")
    print("Создана:", ticket.id, ticket.title, ticket.status)

    assign_ticket(repo, ticket.id, agent.id)
    print("Взята в работу:", ticket.status, "исполнитель:", ticket.assignee_id)

    add_comment(repo, ticket.id, agent.id, "Проверяю драйверы")
    print("Комментариев:", len(get_ticket_comments(repo, ticket.id)))

    resolve_ticket(repo, ticket.id, agent.id, "Переустановлен драйвер")
    print("Решена:", ticket.status, ticket.resolved_at)

    close_ticket(repo, ticket.id)
    print("Закрыта:", ticket.status)
    print("Сводка:", status_summary(repo))

    print("\n=== Сценарий 2: ошибки и границы ===")
    t2 = create_ticket(repo, client.id, "Медленный интернет", "Скорость ниже 1 Мбит/с", priority="high")

    try:
        resolve_ticket(repo, t2.id, agent.id, "готово")
    except ValueError as e:
        print("Ожидаемая ошибка (заявка ещё новая):", e)

    assign_ticket(repo, t2.id, agent.id)
    try:
        add_comment(repo, t2.id, agent.id, "x" * 501)
    except ValueError as e:
        print("Ожидаемая ошибка (длинный комментарий):", e)

    print("Поиск high:", [t.id for t in search_tickets(repo, priority="high")])
    print("Очередь:", [t.id for t in build_queue(repo)])


if __name__ == "__main__":
    run_demo()