import tempfile
import unittest
from pathlib import Path

from storage.repository import Repository
from modules.user_service import (
    register_account, authenticate, block_user, unblock_user,
    change_role, change_password,
)
from modules.ticket_service import (
    create_ticket, assign_ticket, resolve_ticket, close_ticket, search_tickets,
)
from modules.notification_service import (
    get_notifications, unread_count, mark_all_read,
)
from modules.rbac import has_permission, require_permission


class AuthRbacTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.repo = Repository(Path(self.tmp.name) / "data.json")
        self.admin = register_account(self.repo, "admin", "admin123",
                                      "Админ", "a@x.com", "admin")
        self.agent = register_account(self.repo, "agent", "agent123",
                                      "Агент", "ag@x.com", "agent")
        self.client = register_account(self.repo, "client", "client123",
                                       "Клиент", "c@x.com", "client")
        self.client2 = register_account(self.repo, "client2", "client2pw",
                                        "Клиент 2", "c2@x.com", "client")

    def tearDown(self):
        self.tmp.cleanup()

    def test_29_password_not_plain(self):
        self.assertNotIn("admin123", self.admin.password_hash)
        self.assertTrue(self.admin.password_hash.startswith("pbkdf2_sha256$"))

    def test_30_authenticate_ok(self):
        u = authenticate(self.repo, "admin", "admin123")
        self.assertEqual(u.id, self.admin.id)

    def test_31_authenticate_wrong_password(self):
        with self.assertRaises(ValueError):
            authenticate(self.repo, "admin", "wrong")

    def test_32_authenticate_unknown_user(self):
        with self.assertRaises(ValueError):
            authenticate(self.repo, "nobody", "x")

    def test_33_duplicate_username_rejected(self):
        with self.assertRaises(ValueError):
            register_account(self.repo, "admin", "other", "X", "x@x.com", "client")

    def test_34_blocked_user_cannot_login(self):
        block_user(self.repo, self.client.id)
        with self.assertRaises(ValueError):
            authenticate(self.repo, "client", "client123")

    def test_35_unblock_restores_login(self):
        block_user(self.repo, self.client.id)
        unblock_user(self.repo, self.client.id)
        u = authenticate(self.repo, "client", "client123")
        self.assertEqual(u.id, self.client.id)

    def test_36_change_password(self):
        change_password(self.repo, self.client.id, "client123", "newpw123")
        u = authenticate(self.repo, "client", "newpw123")
        self.assertEqual(u.id, self.client.id)

    def test_37_change_password_wrong_old(self):
        with self.assertRaises(ValueError):
            change_password(self.repo, self.client.id, "wrong", "newpw123")

    def test_38_has_permission_matrix(self):
        self.assertTrue(has_permission("admin", "user.block"))
        self.assertTrue(has_permission("agent", "ticket.resolve"))
        self.assertFalse(has_permission("client", "ticket.resolve"))
        self.assertFalse(has_permission("agent", "user.block"))

    def test_39_require_permission_raises(self):
        with self.assertRaises(PermissionError):
            require_permission("client", "user.block")

    def test_40_cannot_block_last_admin(self):
        with self.assertRaises(ValueError):
            block_user(self.repo, self.admin.id)

    def test_41_cannot_demote_last_admin(self):
        with self.assertRaises(ValueError):
            change_role(self.repo, self.admin.id, "client")

    def test_42_client_sees_only_own(self):
        t1 = create_ticket(self.repo, self.client.id, "A", "Описание один")
        create_ticket(self.repo, self.client2.id, "B", "Описание два")
        result = search_tickets(self.repo, viewer=self.client)
        self.assertEqual([t.id for t in result], [t1.id])

    def test_43_admin_sees_all(self):
        create_ticket(self.repo, self.client.id, "A", "Описание один")
        create_ticket(self.repo, self.client2.id, "B", "Описание два")
        result = search_tickets(self.repo, viewer=self.admin)
        self.assertEqual(len(result), 2)

    def test_44_notification_on_assign(self):
        t = create_ticket(self.repo, self.client.id, "A", "Описание один")
        assign_ticket(self.repo, t.id, self.agent.id)
        notifs = get_notifications(self.repo, self.agent.id)
        self.assertEqual(len(notifs), 1)
        self.assertEqual(notifs[0].event_type, "ticket_assigned")

    def test_45_unread_count(self):
        t = create_ticket(self.repo, self.client.id, "A", "Описание один")
        assign_ticket(self.repo, t.id, self.agent.id)
        self.assertEqual(unread_count(self.repo, self.agent.id), 1)

    def test_46_mark_all_read(self):
        t = create_ticket(self.repo, self.client.id, "A", "Описание один")
        assign_ticket(self.repo, t.id, self.agent.id)
        n = mark_all_read(self.repo, self.agent.id)
        self.assertEqual(n, 1)
        self.assertEqual(unread_count(self.repo, self.agent.id), 0)

    def test_47_notification_persists(self):
        t = create_ticket(self.repo, self.client.id, "A", "Описание один")
        assign_ticket(self.repo, t.id, self.agent.id)
        reloaded = Repository(self.repo.path)
        self.assertEqual(len(reloaded.notifications), 1)


if __name__ == "__main__":
    unittest.main()