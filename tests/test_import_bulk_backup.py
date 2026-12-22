import tempfile
import unittest
from pathlib import Path

from storage.repository import Repository
from modules.user_service import register_account
from modules.ticket_service import create_ticket, assign_ticket
from modules.import_service import preview_tickets_import, apply_tickets_import
from modules.bulk_service import (
    bulk_assign_tickets, bulk_close_tickets, bulk_change_priority,
)
from modules.backup_service import (
    create_backup, list_backups, verify_backup, restore_backup,
)


class ImportBulkBackupTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.repo_path = Path(self.tmp.name) / "data.json"
        self.repo = Repository(self.repo_path)
        self.admin = register_account(self.repo, "admin", "admin123",
                                      "Админ", "a@x.com", "admin")
        self.agent = register_account(self.repo, "agent", "agent123",
                                      "Агент", "ag@x.com", "agent")
        self.client = register_account(self.repo, "client", "client123",
                                       "Клиент", "c@x.com", "client")
        self.backups_dir = Path(self.tmp.name) / "backups"

    def tearDown(self):
        self.tmp.cleanup()

    # ---- Импорт ----
    def test_48_import_valid_csv(self):
        csv_text = (
            "title,description,author_id,category,priority\n"
            f"Импорт1,Описание импорт1,{self.client.id},general,medium\n"
            f"Импорт2,Описание импорт2,{self.client.id},network,high\n"
        )
        preview = preview_tickets_import(self.repo, csv_text)
        self.assertTrue(preview["ok"])
        self.assertEqual(preview["valid_count"], 2)
        self.assertEqual(preview["error_count"], 0)
        result = apply_tickets_import(self.repo, preview["valid"], actor=self.admin)
        self.assertEqual(result["created"], 2)

    def test_49_import_empty_file(self):
        preview = preview_tickets_import(self.repo, "")
        self.assertFalse(preview["ok"])

    def test_50_import_missing_columns(self):
        preview = preview_tickets_import(self.repo, "title,description\nfoo,bar\n")
        self.assertFalse(preview["ok"])
        self.assertIn("author_id", preview["error"])

    def test_51_import_empty_field(self):
        csv_text = (
            "title,description,author_id,category,priority\n"
            f",Описание,{self.client.id},general,medium\n"
        )
        preview = preview_tickets_import(self.repo, csv_text)
        self.assertTrue(preview["ok"])
        self.assertEqual(preview["valid_count"], 0)
        self.assertEqual(preview["error_count"], 1)

    def test_52_import_duplicate(self):
        csv_text = (
            "title,description,author_id,category,priority\n"
            f"Импорт1,Описание импорт1,{self.client.id},general,medium\n"
        )
        p1 = preview_tickets_import(self.repo, csv_text)
        apply_tickets_import(self.repo, p1["valid"], actor=self.admin)
        p2 = preview_tickets_import(self.repo, csv_text)
        self.assertEqual(p2["valid_count"], 0)
        self.assertEqual(p2["duplicate_count"], 1)

    def test_53_import_nonexistent_author(self):
        csv_text = (
            "title,description,author_id,category,priority\n"
            "Импорт1,Описание импорт1,999,general,medium\n"
        )
        preview = preview_tickets_import(self.repo, csv_text)
        self.assertEqual(preview["valid_count"], 0)
        self.assertEqual(preview["error_count"], 1)
        self.assertIn("не найден", preview["errors"][0]["reason"])

    # ---- Массовые операции ----
    def test_54_bulk_assign_success(self):
        t1 = create_ticket(self.repo, self.client.id, "Bulk1", "Описание bulk1")
        t2 = create_ticket(self.repo, self.client.id, "Bulk2", "Описание bulk2")
        result = bulk_assign_tickets(self.repo, [t1.id, t2.id],
                                     self.agent.id, actor=self.admin)
        self.assertEqual(len(result["ok"]), 2)
        self.assertEqual(len(result["failed"]), 0)
        self.assertEqual(t1.status, "in_progress")
        self.assertEqual(t2.status, "in_progress")

    def test_55_bulk_assign_partial(self):
        t1 = create_ticket(self.repo, self.client.id, "Bulk1", "Описание bulk1")
        result = bulk_assign_tickets(self.repo, [t1.id, 999],
                                     self.agent.id, actor=self.admin)
        self.assertEqual(len(result["ok"]), 1)
        self.assertEqual(len(result["failed"]), 1)

    def test_56_bulk_without_permission(self):
        t1 = create_ticket(self.repo, self.client.id, "Bulk1", "Описание bulk1")
        with self.assertRaises(PermissionError):
            bulk_assign_tickets(self.repo, [t1.id],
                                self.agent.id, actor=self.client)

    def test_57_bulk_close_and_priority(self):
        t1 = create_ticket(self.repo, self.client.id, "Bulk1", "Описание bulk1")
        t2 = create_ticket(self.repo, self.client.id, "Bulk2", "Описание bulk2")
        # change priority — ok
        r1 = bulk_change_priority(self.repo, [t1.id, t2.id], "high", actor=self.admin)
        self.assertEqual(len(r1["ok"]), 2)
        self.assertEqual(t1.priority, "high")
        # close — fails because tickets are new
        r2 = bulk_close_tickets(self.repo, [t1.id, t2.id], actor=self.admin)
        self.assertEqual(len(r2["ok"]), 0)
        self.assertEqual(len(r2["failed"]), 2)

    # ---- Резервные копии ----
    def test_58_create_backup(self):
        create_ticket(self.repo, self.client.id, "Backup1", "Описание для бэкапа")
        result = create_backup(self.repo, backups_dir=self.backups_dir,
                               actor=self.admin)
        self.assertTrue(Path(result["path"]).exists())
        self.assertIn("backup_", result["path"])
        self.assertEqual(len(list_backups(self.backups_dir)), 1)

    def test_59_restore_backup(self):
        create_ticket(self.repo, self.client.id, "Backup1", "Описание до бэкапа")
        backup = create_backup(self.repo, backups_dir=self.backups_dir,
                               actor=self.admin)
        create_ticket(self.repo, self.client.id, "AfterBackup",
                      "Описание после бэкапа")
        self.assertEqual(len(self.repo.tickets), 2)

        restore_backup(self.repo, backup["path"], actor=self.admin,
                       backups_dir=self.backups_dir)
        self.assertEqual(len(self.repo.tickets), 1)
        self.assertEqual(self.repo.tickets[0].title, "Backup1")

        # safety backup created
        self.assertGreaterEqual(len(list_backups(self.backups_dir)), 2)

    def test_60_verify_backup_valid_and_corrupt(self):
        create_ticket(self.repo, self.client.id, "Backup1", "Описание")
        backup = create_backup(self.repo, backups_dir=self.backups_dir,
                               actor=self.admin)
        ok, _ = verify_backup(backup["path"])
        self.assertTrue(ok)

        Path(backup["path"]).write_text("not json", encoding="utf-8")
        ok2, _ = verify_backup(backup["path"])
        self.assertFalse(ok2)

        with self.assertRaises(ValueError):
            restore_backup(self.repo, backup["path"], actor=self.admin,
                           backups_dir=self.backups_dir)


if __name__ == "__main__":
    unittest.main()