import tempfile
from unittest import mock
import unittest
from pathlib import Path

import merge_quest_translations as merge


def write_quests(root: Path, title: str) -> Path:
    quests = root / "quests"
    quests.mkdir(parents=True)
    (quests / "chapter.snbt").write_text(
        '{\n\tid: "AAAAAAAAAAAAAAAA"\n\ttitle: "%s"\n'
        '\tquests: [{id: "BBBBBBBBBBBBBBBB", title: "Quest %s"}]\n}\n' % (title, title),
        encoding="utf-8")
    return quests


class MergeQuestTranslationsTests(unittest.TestCase):
    def test_dry_run_writes_nothing(self):
        with tempfile.TemporaryDirectory() as tmp:
            base = Path(tmp)
            public = write_quests(base / "public", "开始")
            pack = {"name": "Pack-1.0", "public": str(public), "merge": False}
            merge.process_pack(pack, base / "repo", execute=False)
            self.assertFalse((base / "repo" / "Pack-1.0").exists())

    def test_merge_replaces_text_and_backs_up_existing_pack(self):
        with tempfile.TemporaryDirectory() as tmp:
            base = Path(tmp)
            public = write_quests(base / "public", "开始")
            private = write_quests(base / "private", "Comece aqui")
            repo = base / "repo"
            old = repo / "Pack-1.0"
            old.mkdir(parents=True)
            (old / "old.txt").write_text("traducao antiga", encoding="utf-8")
            pack = {"name": "Pack-1.0", "public": str(public),
                    "private": str(private), "merge": True}
            merge.process_pack(pack, repo, execute=True)
            chapter = (repo / "Pack-1.0/config/ftbquests/chapter.snbt").read_text(
                encoding="utf-8")
            self.assertIn("Comece aqui", chapter)
            self.assertNotIn("开始", chapter)
            backups = list(repo.glob("Pack-1.0.backup-*"))
            self.assertEqual(len(backups), 1)
            self.assertEqual((backups[0] / "old.txt").read_text(encoding="utf-8"),
                             "traducao antiga")

    def test_missing_public_folder_aborts(self):
        with tempfile.TemporaryDirectory() as tmp:
            base = Path(tmp)
            pack = {"name": "Pack-1.0", "public": str(base / "nada"), "merge": False}
            with self.assertRaises(SystemExit):
                merge.process_pack(pack, base / "repo", execute=True)

    def test_public_inside_destination_is_refused(self):
        with tempfile.TemporaryDirectory() as tmp:
            base = Path(tmp)
            repo = base / "repo"
            public = write_quests(repo / "Pack-1.0" / "config", "开始")
            pack = {"name": "Pack-1.0", "public": str(public), "merge": False}
            with self.assertRaises(SystemExit):
                merge.process_pack(pack, repo, execute=True)

    def test_copy_failure_restores_backup(self):
        with tempfile.TemporaryDirectory() as tmp:
            base = Path(tmp)
            public = write_quests(base / "public", "开始")
            repo = base / "repo"
            old = repo / "Pack-1.0"
            old.mkdir(parents=True)
            (old / "old.txt").write_text("traducao antiga", encoding="utf-8")
            pack = {"name": "Pack-1.0", "public": str(public), "merge": False}
            with mock.patch.object(merge.shutil, "copytree",
                                   side_effect=OSError("disco cheio")):
                with self.assertRaises(OSError):
                    merge.process_pack(pack, repo, execute=True)
            self.assertEqual((old / "old.txt").read_text(encoding="utf-8"),
                             "traducao antiga")
            self.assertEqual(list(repo.glob("Pack-1.0.backup-*")), [])

    def test_pack_name_cannot_escape_repository(self):
        with tempfile.TemporaryDirectory() as tmp:
            base = Path(tmp)
            public = write_quests(base / "public", "开始")
            pack = {"name": "../fora", "public": str(public), "merge": False}
            with self.assertRaises(SystemExit):
                merge.process_pack(pack, base / "repo", execute=True)


if __name__ == "__main__":
    unittest.main()
