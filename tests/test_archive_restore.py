import tempfile
import unittest
from pathlib import Path

from storage.repository import Repository
from modules.user_service import register_account
from modules.ticket_service import (
    create_ticket, assign_ticket, resolve_ticket, close_ticket,
    archive_ticket, restore_ticket, search_tickets,
)
from modules.comment_service import add_comment


class ArchiveRestoreTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.repo = Repository(Path(self.tmp.name) / "data.json")
        self.admin = register_account(self.repo, "admin", "admin123",
                                      "Админ", "a@x.com", "admin")
        self.agent = register_account(self.repo, "agent", "agent123",
                                      "Агент", "ag@x.com", "agent")
        self.client = register_account(self.repo, "client", "client123",
                                       "Клиент", "c@x.com", "client")

    def tearDown(self):
        self.tmp.cleanup()

    def _make_closed_ticket(self, title="ArchiveTest"):
        t = create_ticket(self.repo, self.client.id, title,
                          "Описание для архивирования")
        assign_ticket(self.repo, t.id, self.agent.id)
        resolve_ticket(self.repo, t.id, self.agent.id, "Готово")
        close_ticket(self.repo, t.id)
        return t

    def test_61_archive_closed_ticket(self):
        t = self._make_closed_ticket()
        archive_ticket(self.repo, t.id, actor=self.admin)
        self.assertEqual(t.status, "archived")
        self.assertIsNotNone(t.archived_at)

    def test_62_restore_archived_ticket(self):
        t = self._make_closed_ticket()
        archive_ticket(self.repo, t.id, actor=self.admin)
        restore_ticket(self.repo, t.id, actor=self.admin)
        self.assertEqual(t.status, "closed")
        self.assertIsNone(t.archived_at)

    def test_63_archive_not_closed_forbidden(self):
        t = create_ticket(self.repo, self.client.id, "NewTicket",
                          "Описание новой заявки")
        with self.assertRaises(ValueError):
            archive_ticket(self.repo, t.id, actor=self.admin)

    def test_64_archive_already_archived_forbidden(self):
        t = self._make_closed_ticket()
        archive_ticket(self.repo, t.id, actor=self.admin)
        with self.assertRaises(ValueError):
            archive_ticket(self.repo, t.id, actor=self.admin)

    def test_65_restore_not_archived_forbidden(self):
        t = create_ticket(self.repo, self.client.id, "NewTicket",
                          "Описание новой заявки")
        with self.assertRaises(ValueError):
            restore_ticket(self.repo, t.id, actor=self.admin)

    def test_66_restore_author_deleted_conflict(self):
        t = self._make_closed_ticket()
        archive_ticket(self.repo, t.id, actor=self.admin)
        self.repo.users.remove(self.client)
        with self.assertRaises(ValueError):
            restore_ticket(self.repo, t.id, actor=self.admin)

    def test_67_archive_persists_after_reload(self):
        t = self._make_closed_ticket()
        archive_ticket(self.repo, t.id, actor=self.admin)
        reloaded = Repository(self.repo.path)
        archived = next(x for x in reloaded.tickets if x.id == t.id)
        self.assertEqual(archived.status, "archived")
        self.assertIsNotNone(archived.archived_at)

    def test_68_archive_without_permission(self):
        t = self._make_closed_ticket()
        with self.assertRaises(PermissionError):
            archive_ticket(self.repo, t.id, actor=self.client)

    def test_69_restore_without_permission(self):
        t = self._make_closed_ticket()
        archive_ticket(self.repo, t.id, actor=self.admin)
        with self.assertRaises(PermissionError):
            restore_ticket(self.repo, t.id, actor=self.client)

    def test_70_archived_hidden_by_default(self):
        t1 = create_ticket(self.repo, self.client.id, "Visible",
                           "Описание видимой заявки")
        t2 = self._make_closed_ticket("ArchivedOne")
        archive_ticket(self.repo, t2.id, actor=self.admin)

        visible = search_tickets(self.repo)
        ids = [t.id for t in visible]
        self.assertIn(t1.id, ids)
        self.assertNotIn(t2.id, ids)

        all_tickets = search_tickets(self.repo, include_archived=True)
        self.assertIn(t2.id, [t.id for t in all_tickets])

    def test_71_history_preserved(self):
        t = create_ticket(self.repo, self.client.id, "HistoryTest",
                          "Описание для истории")
        add_comment(self.repo, t.id, self.client.id, "Комментарий до закрытия")
        assign_ticket(self.repo, t.id, self.agent.id)
        resolve_ticket(self.repo, t.id, self.agent.id, "Готово")
        close_ticket(self.repo, t.id)
        archive_ticket(self.repo, t.id, actor=self.admin)
        restore_ticket(self.repo, t.id, actor=self.admin)

        comments = [c for c in self.repo.comments if c.ticket_id == t.id]
        self.assertEqual(len(comments), 1)

        action_types = [a.action_type for a in self.repo.actions
                        if a.entity_type == "ticket" and a.entity_id == t.id]
        self.assertIn("archive", action_types)
        self.assertIn("restore", action_types)


if __name__ == "__main__":
    unittest.main()