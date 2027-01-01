import json
import tempfile
import unittest
from argparse import Namespace
from pathlib import Path

import string_translate as st


def write_rows(base: Path, rows: list[dict]) -> Path:
    path = base / "translations.jsonl"
    path.write_text("".join(json.dumps(r, ensure_ascii=False) + "\n" for r in rows),
                    encoding="utf-8")
    return path


def row(source: str, translation: str) -> dict:
    return {"id": "x", "relpath": "a.snbt", "line": 1, "span_start": 0,
            "span_end": 0, "quote": "double", "source": source,
            "translation": translation, "protected": st.protected_tokens(source)}


class CheckTests(unittest.TestCase):
    def check(self, rows):
        with tempfile.TemporaryDirectory() as tmp:
            path = write_rows(Path(tmp), rows)
            return st.cmd_check(Namespace(translations=str(path)))

    def test_clean_translation_passes(self):
        self.assertEqual(self.check([row("开始 &a游戏", "Comece &a o jogo")]), 0)

    def test_pending_translation_fails(self):
        self.assertEqual(self.check([row("开始", "")]), 1)

    def test_remaining_chinese_fails(self):
        self.assertEqual(self.check([row("开始游戏", "Comece 开始")]), 1)

    def test_whitespace_only_translation_is_pending(self):
        self.assertEqual(self.check([row("开始", "   ")]), 1)

    def test_broken_protected_token_fails(self):
        self.assertEqual(self.check([row("开始 &a游戏 {player}", "Comece o jogo")]), 1)


    def test_empty_file_fails(self):
        self.assertEqual(self.check([]), 1)

    def test_duplicate_ids_fail(self):
        rows = [row("开始", "Comece"), row("结束", "Termine")]
        self.assertEqual(self.check(rows), 1)


class ApplyTests(unittest.TestCase):
    def test_apply_refuses_broken_tokens(self):
        with tempfile.TemporaryDirectory() as tmp:
            base = Path(tmp)
            root = base / "root"
            root.mkdir()
            (root / "a.snbt").write_text('{title: "开始 &a游戏"}', encoding="utf-8")
            rows = [row("开始 &a游戏", "Comece o jogo")]
            rows[0]["span_start"] = 8
            rows[0]["span_end"] = 8 + len('"开始 &a游戏"')
            path = write_rows(base, rows)
            args = Namespace(root=str(root), translations=str(path),
                             out=str(base / "out"), force=False, allow_warnings=False)
            with self.assertRaises(SystemExit):
                st.cmd_apply(args)
            self.assertFalse((base / "out").exists())


    def test_apply_refuses_output_inside_source(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp) / "root"
            root.mkdir()
            path = write_rows(Path(tmp), [row("开始", "Comece")])
            args = Namespace(root=str(root), translations=str(path),
                             out=str(root / "out"), force=True, allow_warnings=False)
            with self.assertRaises(SystemExit):
                st.cmd_apply(args)

    def test_apply_refuses_overlapping_spans(self):
        with tempfile.TemporaryDirectory() as tmp:
            base = Path(tmp)
            root = base / "root"
            root.mkdir()
            (root / "a.snbt").write_text('{title: "开始游戏结束"}', encoding="utf-8")
            first = row("开始游戏结束", "Comece e termine")
            first.update(span_start=8, span_end=8 + len('"开始游戏结束"'))
            second = row("游戏", "jogo")
            second.update(id="y", span_start=11, span_end=13)
            path = write_rows(base, [first, second])
            args = Namespace(root=str(root), translations=str(path),
                             out=str(base / "out"), force=False, allow_warnings=False)
            with self.assertRaises(SystemExit):
                st.cmd_apply(args)


class ExtractTests(unittest.TestCase):
    def test_single_quoted_strings_are_extracted(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            path = root / "a.snbt"
            path.write_text("{displayName: '{\"text\":\"开始游戏\"}'}", encoding="utf-8")
            rows = list(st.extract_file(path, root, "zh"))
            self.assertEqual(len(rows), 1)
            self.assertEqual(rows[0]["quote"], "single")


    def test_nested_quotes_extract_only_outermost(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            path = root / "a.snbt"
            path.write_text("{title: \"他说'开始'的话\"}", encoding="utf-8")
            rows = list(st.extract_file(path, root, "zh"))
            self.assertEqual(len(rows), 1)
            self.assertEqual(rows[0]["quote"], "double")


    def test_apostrophes_outside_snbt_do_not_swallow_strings(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            path = root / "a.js"
            path.write_text('const s = "don\'t"; const t = "开始游戏"; const u = "can\'t";',
                            encoding="utf-8")
            rows = list(st.extract_file(path, root, "zh"))
            self.assertEqual([r["source"] for r in rows], ["开始游戏"])


    def test_apostrophes_in_double_strings_do_not_hide_single_strings(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            path = root / "a.snbt"
            path.write_text("{a:\"don't 开始\", b:'结束游戏', c:\"can't 完成\"}",
                            encoding="utf-8")
            rows = list(st.extract_file(path, root, "zh"))
            self.assertEqual([r["source"] for r in rows],
                             ["don't 开始", "can't 完成", "结束游戏"])


if __name__ == "__main__":
    unittest.main()
