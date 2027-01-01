"""Validate translated FTB Quests files across every pack in the repository.

Checks, per pack folder (PT-BR at the repository root, English under en_us/):
- every .snbt quest file parses with the same parser the packager uses;
- no object id is duplicated inside a pack;
- no title/subtitle/description/lock_message still contains Chinese text
  (custom material glyphs that intentionally stay in Chinese are allowed);
- empty .snbt files are reported as warnings.

Older packs may carry accumulated issues, so by default problems are only
reported. Pass --strict-pack NAME (repeatable) to make problems in those
packs fail the run, or --all-strict to fail on any pack. The CI enforces the
recent packs and reports the rest, so legacy debt stays visible without
turning every pull request red.

Usage: python tools/validate_translations.py [--root PATH]
           [--strict-pack GregTech-Leisure-Enhanced-4.0] [--all-strict]
"""
from __future__ import annotations

import argparse
import json
import re
import sys
from collections import Counter
from pathlib import Path

from quest_text import fields, strings

CJK = re.compile(r"[㐀-䶿一-鿿豈-﫿]")
# Custom material glyphs that intentionally stay in Chinese.
CJK_ALLOWLIST = set("鿫鿏鿭鿔锘铹")
# Pattern-provider mapping names that must be typed exactly as shown, so the
# Chinese term stays in the translated text next to its translation.
CJK_ALLOWED_TERMS = ("聚爆", "电路装配", "超时空", "电路组装")
# Credits chapter: contributor and sponsor nicknames are proper names and
# stay in Chinese in every language.
CJK_EXEMPT_FILES = {"1051E55CD6BF7E7B.snbt"}
# FTB Quests object ids are 16 hex characters. Item ids inside tasks and
# rewards also use an "id:" key ("minecraft:iron_ingot"), so matching every
# id: value would report thousands of false duplicates.
ID_RE = re.compile(r'(?<![A-Za-z0-9_])id:\s*"([0-9A-Fa-f]{16})"')
QUESTS_REL = Path("config/ftbquests/quests")


def discover_packs(root: Path) -> list[tuple[str, Path]]:
    packs = []
    for child in sorted(root.iterdir()):
        if not child.is_dir() or child.name.startswith(".") or child.name == "tools":
            continue
        if child.name == "en_us":
            for sub in sorted(child.iterdir()):
                if sub.is_dir() and (sub / QUESTS_REL).is_dir():
                    packs.append((f"en_us/{sub.name}", sub))
        elif (child / QUESTS_REL).is_dir():
            packs.append((child.name, child))
    return packs


def has_untranslated_cjk(text: str) -> bool:
    for term in CJK_ALLOWED_TERMS:
        text = text.replace(term, "")
    return any(ch not in CJK_ALLOWLIST for ch in CJK.findall(text))


def validate_pack(name: str, pack_dir: Path) -> dict:
    quests_dir = pack_dir / QUESTS_REL
    files = sorted(quests_dir.rglob("*.snbt"))
    errors: list[str] = []
    warnings: list[str] = []
    ids: Counter = Counter()
    text_fields = 0
    cjk_fields = 0

    for path in files:
        rel = path.relative_to(pack_dir).as_posix()
        raw = path.read_bytes()
        if not raw.strip():
            warnings.append(f"{rel}: empty file")
            continue
        try:
            text = raw.decode("utf-8")
        except UnicodeDecodeError as exc:
            errors.append(f"{rel}: not valid UTF-8 ({exc})")
            continue
        ids.update(ID_RE.findall(text))
        try:
            _, text_nodes = fields(text)
        except Exception as exc:  # parser raises ValueError/AssertionError/IndexError
            errors.append(f"{rel}: SNBT parse error ({type(exc).__name__}: {exc})")
            continue
        for (ident, key), node in text_nodes.items():
            text_fields += 1
            if path.name not in CJK_EXEMPT_FILES and any(
                    has_untranslated_cjk(value) for value in strings(node)):
                cjk_fields += 1
                errors.append(f"{rel}: {key} of {ident} still contains Chinese text")

    duplicates = sorted(ident for ident, count in ids.items() if count > 1)
    for ident in duplicates:
        errors.append(f"duplicate object id in pack: {ident} ({ids[ident]} occurrences)")

    return {
        "pack": name,
        "files": len(files),
        "text_fields": text_fields,
        "cjk_fields": cjk_fields,
        "duplicate_ids": duplicates,
        "errors": errors,
        "warnings": warnings,
    }


def validate(root: Path, strict_packs: set[str], all_strict: bool = False,
             only_packs: set[str] | None = None) -> tuple[list[dict], int]:
    results = []
    exit_code = 0
    for name, pack_dir in discover_packs(root):
        if only_packs and name not in only_packs:
            continue
        result = validate_pack(name, pack_dir)
        result["strict"] = all_strict or name in strict_packs
        results.append(result)
        if result["strict"] and result["errors"]:
            exit_code = 1
    return results, exit_code


def coverage_markdown(results: list[dict]) -> str:
    """Markdown table of translation coverage per pack.

    Coverage is the share of quest text fields with no remaining Chinese
    (proper names in the credits chapter and pattern-provider mapping
    names that must stay in Chinese do not count against it).
    """
    lines = [
        "# Cobertura de tradução",
        "",
        "Gerado por `python tools/validate_translations.py --coverage-md docs/COBERTURA.md`.",
        "Cobertura é a parcela dos campos de texto das quests sem chinês restante;",
        "nomes próprios dos créditos e nomes de mapeamento do fornecedor de padrões,",
        "que precisam ficar em chinês, não contam contra.",
        "",
        "| Pacote | Idioma | Arquivos | Campos de texto | Com chinês | Cobertura | IDs duplicados |",
        "| --- | --- | ---: | ---: | ---: | ---: | ---: |",
    ]
    for result in results:
        pack = result["pack"]
        language = "Inglês" if pack.startswith("en_us/") else "PT-BR"
        name = pack.removeprefix("en_us/")
        fields = result["text_fields"]
        coverage = 100.0 * (fields - result["cjk_fields"]) / fields if fields else 100.0
        lines.append(
            f"| {name} | {language} | {result['files']} | {fields} | "
            f"{result['cjk_fields']} | {coverage:.2f}% | {len(result['duplicate_ids'])} |")
    lines.append("")
    return "\n".join(lines)


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", default=str(Path(__file__).resolve().parents[1]),
                        help="repository root (default: parent of tools/)")
    parser.add_argument("--strict-pack", action="append", default=[],
                        help="pack name whose errors fail the run; repeatable. "
                             "English packs use the en_us/ prefix.")
    parser.add_argument("--all-strict", action="store_true",
                        help="fail on errors in every pack")
    parser.add_argument("--pack", action="append", default=[],
                        help="only validate this pack; repeatable. The CI uses this to "
                             "check the recent packs without scanning every legacy "
                             "version on each pull request.")
    parser.add_argument("--json", action="store_true", help="print the full report as JSON")
    parser.add_argument("--coverage-md", metavar="PATH",
                        help="also write a Markdown coverage table to PATH")
    args = parser.parse_args(argv)

    results, exit_code = validate(Path(args.root), set(args.strict_pack), args.all_strict,
                                  set(args.pack) or None)

    if args.coverage_md:
        Path(args.coverage_md).write_text(coverage_markdown(results), encoding="utf-8")
        print(f"Coverage table written to {args.coverage_md}")

    if args.json:
        print(json.dumps(results, ensure_ascii=False, indent=2))
    else:
        for result in results:
            mode = "strict" if result["strict"] else "report"
            print(f"[{mode}] {result['pack']}: {result['files']} files, "
                  f"{result['text_fields']} text fields, {result['cjk_fields']} with Chinese, "
                  f"{len(result['duplicate_ids'])} duplicate ids, "
                  f"{len(result['errors'])} errors, {len(result['warnings'])} warnings")
            for warning in result["warnings"]:
                print(f"  warning: {warning}")
            # Keep logs readable: show the first errors, count the rest.
            for error in result["errors"][:20]:
                print(f"  error: {error}")
            if len(result["errors"]) > 20:
                print(f"  ... and {len(result['errors']) - 20} more errors")
        if exit_code:
            print("Translation validation FAILED for strict packs.", file=sys.stderr)
        else:
            print("Translation validation passed for strict packs "
                  "(other packs are report-only).")
    return exit_code


if __name__ == "__main__":
    raise SystemExit(main())
