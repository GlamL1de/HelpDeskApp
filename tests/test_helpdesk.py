import tempfile
import unittest
from pathlib import Path

from storage.repository import Repository
from modules.user_service import register_user, update_user, delete_user
from modules.ticket_service import (
    create_ticket, assign_ticket, resolve_ticket, close_ticket,
    archive_ticket, update_ticket, search_tickets
)
from modules.comment_service import add_comment, delete_comment
from modules.report_service import build_queue
from modules.analytics_service import (
    total_tickets, tickets_by_status, average_resolution_hours,
    tickets_per_day, analytics_report, open_rate,
)
from modules.export_service import tickets_to_csv, analytics_report_to_csv
from modules.audit_service import list_actions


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

    def test_11_assign_missing_ticket(self):
        with self.assertRaises(ValueError):
            assign_ticket(self.repo, 999, self.agent.id)

    def test_12_assign_not_new_ticket(self):
        t = create_ticket(self.repo, self.client.id, "Тема", "Описание проблемы")
        assign_ticket(self.repo, t.id, self.agent.id)
        with self.assertRaises(ValueError):
            assign_ticket(self.repo, t.id, self.agent.id)

    def test_13_update_ticket(self):
        t = create_ticket(self.repo, self.client.id, "Тема", "Описание проблемы")
        update_ticket(self.repo, t.id, title="Новая тема", priority="high")
        self.assertEqual(t.title, "Новая тема")
        self.assertEqual(t.priority, "high")

    def test_14_delete_user_with_tickets_forbidden(self):
        create_ticket(self.repo, self.client.id, "Тема", "Описание проблемы")
        with self.assertRaises(ValueError):
            delete_user(self.repo, self.client.id)

    def test_15_persistence_after_reload(self):
        create_ticket(self.repo, self.client.id, "Тема", "Описание проблемы")
        reloaded = Repository(self.repo.path)
        self.assertEqual(len(reloaded.tickets), 1)
        self.assertEqual(reloaded.tickets[0].title, "Тема")

    def test_16_build_queue_excludes_closed(self):
        t = create_ticket(self.repo, self.client.id, "Тема", "Описание проблемы")
        assign_ticket(self.repo, t.id, self.agent.id)
        resolve_ticket(self.repo, t.id, self.agent.id, "Готово")
        close_ticket(self.repo, t.id)
        self.assertEqual(build_queue(self.repo), [])

    def test_17_create_duplicate_ticket_forbidden(self):
        create_ticket(self.repo, self.client.id, "Тема", "Описание проблемы")
        with self.assertRaises(ValueError):
            create_ticket(self.repo, self.client.id, "Тема", "Другое описание")

    def test_18_archive_only_closed(self):
        t = create_ticket(self.repo, self.client.id, "Тема", "Описание проблемы")
        with self.assertRaises(ValueError):
            archive_ticket(self.repo, t.id)
        assign_ticket(self.repo, t.id, self.agent.id)
        resolve_ticket(self.repo, t.id, self.agent.id, "Готово")
        close_ticket(self.repo, t.id)
        archive_ticket(self.repo, t.id)
        self.assertEqual(t.status, "archived")

    def test_19_next_id_not_burned_on_error(self):
        with self.assertRaises(ValueError):
            create_ticket(self.repo, self.client.id, "", "Описание проблемы")
        t = create_ticket(self.repo, self.client.id, "Тема", "Описание проблемы")
        self.assertEqual(t.id, 1)

    def test_20_update_closed_ticket_forbidden(self):
        t = create_ticket(self.repo, self.client.id, "Тема", "Описание проблемы")
        assign_ticket(self.repo, t.id, self.agent.id)
        resolve_ticket(self.repo, t.id, self.agent.id, "Готово")
        close_ticket(self.repo, t.id)
        with self.assertRaises(ValueError):
            update_ticket(self.repo, t.id, title="Новая")

    def test_21_sort_desc(self):
        t1 = create_ticket(self.repo, self.client.id, "A", "Описание один", priority="low")
        t2 = create_ticket(self.repo, self.client.id, "B", "Описание два", priority="high")
        res = search_tickets(self.repo, sort_by="priority", sort_order="desc")
        self.assertEqual(res[0].id, t2.id)

    def test_22_multi_filter(self):
        create_ticket(self.repo, self.client.id, "Принтер", "Не печатает",
                      priority="high", category="hardware")
        create_ticket(self.repo, self.client.id, "Почта", "Не приходит письмо",
                      priority="low", category="software")
        res = search_tickets(self.repo, priority="high", category="hardware")
        self.assertEqual(len(res), 1)

    def test_23_analytics_total_and_status(self):
        create_ticket(self.repo, self.client.id, "A", "Описание один")
        create_ticket(self.repo, self.client.id, "B", "Описание два")
        self.assertEqual(total_tickets(self.repo), 2)
        self.assertEqual(tickets_by_status(self.repo).get("new"), 2)

    def test_24_analytics_avg_resolution(self):
        t = create_ticket(self.repo, self.client.id, "A", "Описание один")
        assign_ticket(self.repo, t.id, self.agent.id)
        resolve_ticket(self.repo, t.id, self.agent.id, "Готово")
        self.assertEqual(average_resolution_hours(self.repo), 0.0)  # мгновенно

    def test_25_export_csv_headers(self):
        create_ticket(self.repo, self.client.id, "A", "Описание один")
        csv_bytes = tickets_to_csv(self.repo.tickets)
        text = csv_bytes.decode("utf-8-sig")
        self.assertIn("Тема", text)
        self.assertIn("Статус", text)

    def test_26_audit_log_on_create(self):
        t = create_ticket(self.repo, self.client.id, "A", "Описание один")
        actions = list_actions(self.repo, action_type="create",
                               entity_type="ticket", entity_id=t.id)
        self.assertEqual(len(actions), 1)
        self.assertEqual(actions[0].result, "success")

    def test_27_audit_log_persists_after_reload(self):
        t = create_ticket(self.repo, self.client.id, "A", "Описание один")
        reloaded = Repository(self.repo.path)
        self.assertGreaterEqual(len(reloaded.actions), 1)

    def test_28_audit_before_after_on_update(self):
        t = create_ticket(self.repo, self.client.id, "A", "Описание один")
        update_ticket(self.repo, t.id, title="B")
        actions = list_actions(self.repo, action_type="update",
                               entity_type="ticket", entity_id=t.id)
        self.assertTrue(any(a.before and a.after for a in actions))


if __name__ == "__main__":
    unittest.main()