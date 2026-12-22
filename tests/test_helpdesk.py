import tempfile
import unittest
from pathlib import Path

from storage.repository import Repository
from modules.user_service import register_user
from modules.ticket_service import (
    create_ticket, assign_ticket, resolve_ticket, close_ticket, search_tickets
)
from modules.comment_service import add_comment
from modules.report_service import build_queue


class HelpDeskTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.repo = Repository(Path(self.tmp.name) / "data.json")
        self.client = register_user(self.repo, "Клиент", "c@example.com", "client")
        self.agent = register_user(self.repo, "Агент", "a@example.com", "agent")

    def tearDown(self):
        self.tmp.cleanup()

    # 4 корректных
    def test_1_create_ticket(self):
        t = create_ticket(self.repo, self.client.id, "Тема", "Описание проблемы")
        self.assertEqual(t.status, "new")

    def test_2_assign_and_resolve(self):
        t = create_ticket(self.repo, self.client.id, "Тема", "Описание проблемы")
        assign_ticket(self.repo, t.id, self.agent.id)
        resolve_ticket(self.repo, t.id, self.agent.id, "Исправлено")
        self.assertEqual(t.status, "resolved")

    def test_3_add_comment(self):
        t = create_ticket(self.repo, self.client.id, "Тема", "Описание проблемы")
        c = add_comment(self.repo, t.id, self.client.id, "Уточнение")
        self.assertEqual(c.ticket_id, t.id)

    def test_4_search_filter(self):
        create_ticket(self.repo, self.client.id, "Принтер", "Не печатает", priority="high")
        found = search_tickets(self.repo, priority="high")
        self.assertEqual(len(found), 1)

    # 3 некорректных
    def test_5_bad_email(self):
        with self.assertRaises(ValueError):
            register_user(self.repo, "Плохой", "bad-email", "client")

    def test_6_client_cannot_assign(self):
        t = create_ticket(self.repo, self.client.id, "Тема", "Описание проблемы")
        with self.assertRaises(ValueError):
            assign_ticket(self.repo, t.id, self.client.id)

    def test_7_comment_empty(self):
        t = create_ticket(self.repo, self.client.id, "Тема", "Описание проблемы")
        with self.assertRaises(ValueError):
            add_comment(self.repo, t.id, self.client.id, "   ")

    # 3 граничных
    def test_8_comment_length_500_ok_501_fail(self):
        t = create_ticket(self.repo, self.client.id, "Тема", "Описание проблемы")
        add_comment(self.repo, t.id, self.client.id, "x" * 500)
        with self.assertRaises(ValueError):
            add_comment(self.repo, t.id, self.client.id, "x" * 501)

    def test_9_empty_queue_and_repeat_resolve(self):
        self.assertEqual(build_queue(self.repo), [])
        t = create_ticket(self.repo, self.client.id, "Тема", "Описание проблемы")
        assign_ticket(self.repo, t.id, self.agent.id)
        resolve_ticket(self.repo, t.id, self.agent.id, "Готово")
        with self.assertRaises(ValueError):
            resolve_ticket(self.repo, t.id, self.agent.id, "Ещё раз")

    def test_10_closed_ticket_no_comment(self):
        t = create_ticket(self.repo, self.client.id, "Тема", "Описание проблемы")
        assign_ticket(self.repo, t.id, self.agent.id)
        resolve_ticket(self.repo, t.id, self.agent.id, "Готово")
        close_ticket(self.repo, t.id)
        with self.assertRaises(ValueError):
            add_comment(self.repo, t.id, self.client.id, "Поздно")


if __name__ == "__main__":
    unittest.main()