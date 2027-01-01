import unittest
from pathlib import Path
from tempfile import TemporaryDirectory

import validate_translations


def write_pack(root: Path, name: str, files: dict[str, str]) -> None:
    quests = root / name / "config/ftbquests/quests"
    quests.mkdir(parents=True)
    for filename, content in files.items():
        path = quests / filename
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(content, encoding="utf-8")


class ValidateTranslationsTests(unittest.TestCase):
    def test_clean_pack_passes_strict(self):
        with TemporaryDirectory() as tmp:
            root = Path(tmp)
            write_pack(root, "Pack-1.0", {
                "chapters/a.snbt": '{id: "A" title: "Comece aqui" quests: [{id: "B" title: "Primeira quest"}]}',
            })
            results, code = validate_translations.validate(root, {"Pack-1.0"})
            self.assertEqual(code, 0)
            self.assertEqual(results[0]["errors"], [])
            self.assertEqual(results[0]["text_fields"], 2)

    def test_chinese_text_fails_only_when_strict(self):
        with TemporaryDirectory() as tmp:
            root = Path(tmp)
            write_pack(root, "Pack-1.0", {
                "chapters/a.snbt": '{id: "A" title: "开始"}',
            })
            _, report_code = validate_translations.validate(root, set())
            _, strict_code = validate_translations.validate(root, {"Pack-1.0"})
            self.assertEqual(report_code, 0)
            self.assertEqual(strict_code, 1)

    def test_material_glyphs_are_allowed(self):
        with TemporaryDirectory() as tmp:
            root = Path(tmp)
            write_pack(root, "Pack-1.0", {
                "chapters/a.snbt": '{id: "A" title: "Material 鿫"}',
            })
            results, code = validate_translations.validate(root, {"Pack-1.0"})
            self.assertEqual(code, 0)
            self.assertEqual(results[0]["cjk_fields"], 0)

    def test_duplicate_ids_and_parse_errors_are_reported(self):
        with TemporaryDirectory() as tmp:
            root = Path(tmp)
            write_pack(root, "Pack-1.0", {
                "chapters/a.snbt": '{id: "AAAAAAAAAAAAAAAA" title: "Um"}',
                "chapters/b.snbt": '{id: "AAAAAAAAAAAAAAAA" title: "Dois"}',
                "chapters/broken.snbt": '{id: "C" title: ',
            })
            results, code = validate_translations.validate(root, {"Pack-1.0"})
            self.assertEqual(code, 1)
            self.assertEqual(results[0]["duplicate_ids"], ["AAAAAAAAAAAAAAAA"])
            self.assertTrue(any("parse error" in e for e in results[0]["errors"]))

    def test_empty_file_is_a_warning_not_an_error(self):
        with TemporaryDirectory() as tmp:
            root = Path(tmp)
            write_pack(root, "Pack-1.0", {
                "lang/en_us.snbt": "",
                "chapters/a.snbt": '{id: "A" title: "Ok"}',
            })
            results, code = validate_translations.validate(root, {"Pack-1.0"})
            self.assertEqual(code, 0)
            self.assertEqual(len(results[0]["warnings"]), 1)

    def test_mapping_names_and_credits_are_allowed(self):
        with TemporaryDirectory() as tmp:
            root = Path(tmp)
            write_pack(root, "Pack-1.0", {
                "chapters/a.snbt": '{id: "AAAAAAAAAAAAAAAA" title: "Escreva 聚爆 no campo"}',
                "chapters/1051E55CD6BF7E7B.snbt":
                    '{id: "BBBBBBBBBBBBBBBB" description: ["小川, 山海"]}',
            })
            results, code = validate_translations.validate(root, {"Pack-1.0"})
            self.assertEqual(code, 0)
            self.assertEqual(results[0]["cjk_fields"], 0)

    def test_single_quoted_snbt_strings_parse(self):
        # Item NBT in real chapters uses single-quoted JSON text components
        # such as '{"text":"..."}', which contain braces and colons.
        with TemporaryDirectory() as tmp:
            root = Path(tmp)
            write_pack(root, "Pack-1.0", {"chapters/a.snbt":
                "{id: \"AAAAAAAAAAAAAAAA\" title: \"Ok\" item: {tag: "
                "{displayName: '{\"text\":\"Nome: teste\"}'}}}"})
            results, code = validate_translations.validate(root, {"Pack-1.0"})
            self.assertEqual(code, 0)
            self.assertEqual(results[0]["errors"], [])

    def test_item_ids_are_not_object_id_duplicates(self):
        with TemporaryDirectory() as tmp:
            root = Path(tmp)
            write_pack(root, "Pack-1.0", {"chapters/a.snbt":
                '{id: "0123456789ABCDEF" tasks: [{id: "minecraft:iron_ingot"} '
                '{id: "minecraft:iron_ingot"}]}'})
            results, code = validate_translations.validate(root, {"Pack-1.0"})
            self.assertEqual(code, 0)
            self.assertEqual(results[0]["duplicate_ids"], [])

    def test_pack_filter_limits_the_scan(self):
        with TemporaryDirectory() as tmp:
            root = Path(tmp)
            write_pack(root, "Pack-1.0", {"chapters/a.snbt": '{id: "A" title: "Ok"}'})
            write_pack(root, "Pack-2.0", {"chapters/a.snbt": '{id: "A" title: "开始"}'})
            results, code = validate_translations.validate(
                root, {"Pack-1.0"}, only_packs={"Pack-1.0"})
            self.assertEqual(code, 0)
            self.assertEqual([r["pack"] for r in results], ["Pack-1.0"])

    def test_english_packs_are_discovered_with_prefix(self):
        with TemporaryDirectory() as tmp:
            root = Path(tmp)
            write_pack(root, "en_us/Pack-1.0", {
                "chapters/a.snbt": '{id: "A" title: "Start here"}',
            })
            results, code = validate_translations.validate(root, {"en_us/Pack-1.0"})
            self.assertEqual(code, 0)
            self.assertEqual(results[0]["pack"], "en_us/Pack-1.0")
            self.assertTrue(results[0]["strict"])


if __name__ == "__main__":
    unittest.main()


class CoverageTests(unittest.TestCase):
    def test_coverage_table(self):
        results = [
            {"pack": "GregTech-Leisure-Enhanced-4.0", "files": 51,
             "text_fields": 200, "cjk_fields": 2, "duplicate_ids": []},
            {"pack": "en_us/GregTech-Leisure-Enhanced-4.0", "files": 51,
             "text_fields": 200, "cjk_fields": 0, "duplicate_ids": ["A" * 16]},
        ]
        table = validate_translations.coverage_markdown(results)
        self.assertIn("| GregTech-Leisure-Enhanced-4.0 | PT-BR | 51 | 200 | 2 | 99.00% | 0 |", table)
        self.assertIn("| GregTech-Leisure-Enhanced-4.0 | Inglês | 51 | 200 | 0 | 100.00% | 1 |", table)
