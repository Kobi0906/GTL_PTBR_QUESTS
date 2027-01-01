"""Merge translated quest text from a private instance into a pack folder.

For each pack, the public ftbquests folder is copied into
``<repo>/<pack name>/config/ftbquests`` and the title/subtitle/description/
lock_message fields are replaced with the versions from the private instance
(and optional fallbacks), matched by quest object id. When several sources
have the same object, the one with fewer fields still in Chinese wins.

Paths come from the command line or a JSON config file, never from constants
in this script. Example config:

    [
      {
        "name": "GregTech-Leisure-3.7",
        "public": "D:/packs/GregTech Leisure 3.7/overrides/config/ftbquests",
        "private": "C:/Users/you/PrismLauncher/instances/GTL 3.7/minecraft/config/ftbquests",
        "fallbacks": ["C:/Users/you/PrismLauncher/instances/GTL 7TH/minecraft/config/ftbquests"],
        "merge": true
      }
    ]

Usage:
    python tools/merge_quest_translations.py --config packs.json [--yes]
    python tools/merge_quest_translations.py --name PACK --public PATH \
        --private PATH [--fallback PATH] [--no-merge] [--yes]

Without --yes the script only prints what it would do. With --yes, an
existing pack folder is moved to a timestamped backup next to it before
anything is copied over it; nothing is deleted without that backup.
"""
from __future__ import annotations

import argparse
import json
import re
import shutil
import sys
from datetime import datetime
from pathlib import Path

from quest_text import fields, strings

ROOT = Path(__file__).resolve().parents[1]
CJK = re.compile(r"[㐀-䶿一-鿿豈-﫿]")


def cjk_field_count(text_nodes) -> dict[str, int]:
    """Per object id, how many text fields still contain Chinese."""
    counts: dict[str, int] = {}
    for (ident, _key), node in text_nodes.items():
        if any(CJK.search(value) for value in strings(node)):
            counts[ident] = counts.get(ident, 0) + 1
    return counts


def collect_source_fields(source_roots: list[Path]) -> dict[tuple[str, str], str]:
    """Map (object id, text key) -> raw SNBT text of the best source field."""
    best: dict[tuple[str, str], tuple[int, str]] = {}
    for source_root in source_roots:
        if not source_root.is_dir():
            print(f"AVISO: fonte nao encontrada, ignorando: {source_root}")
            continue
        for path in sorted(source_root.rglob("*.snbt")):
            if "quests_backup" in path.parts:
                continue
            try:
                text = path.read_text(encoding="utf-8")
                _root, nodes = fields(text)
            except Exception as exc:
                print(f"AVISO: nao consegui ler fonte {path}: {exc}")
                continue
            scores = cjk_field_count(nodes)
            for (ident, key), node in nodes.items():
                score = scores.get(ident, 0)
                current = best.get((ident, key))
                if current is None or score < current[0]:
                    best[(ident, key)] = (score, text[node.start:node.end])
    return {key: raw for key, (_score, raw) in best.items()}


def merge_texts(target_root: Path, source_fields: dict[tuple[str, str], str],
                write: bool) -> tuple[int, int]:
    """Replace text fields in target files with the source versions.

    Replacement uses the parser's character offsets, so everything outside
    the replaced fields keeps its original formatting.
    """
    files_changed = 0
    fields_changed = 0
    for path in sorted(target_root.rglob("*.snbt")):
        try:
            text = path.read_text(encoding="utf-8")
            _root, nodes = fields(text)
        except Exception as exc:
            print(f"AVISO: nao consegui ler destino {path}: {exc}")
            continue
        replacements = []
        for (ident, key), node in nodes.items():
            raw = source_fields.get((ident, key))
            if raw is not None and text[node.start:node.end] != raw:
                replacements.append((node.start, node.end, raw))
        if not replacements:
            continue
        files_changed += 1
        fields_changed += len(replacements)
        if write:
            for start, end, raw in sorted(replacements, reverse=True):
                text = text[:start] + raw + text[end:]
            path.write_text(text, encoding="utf-8", newline="\n")
    return files_changed, fields_changed


def strip_build_noise(path: Path) -> None:
    for noisy in path.rglob("*.bak"):
        noisy.unlink()


def process_pack(pack: dict, root: Path, execute: bool) -> None:
    name = pack["name"]
    public = Path(pack["public"]).expanduser()
    if not public.is_dir():
        raise SystemExit(f"{name}: pasta publica nao encontrada: {public}")
    pack_dir = (root / name).resolve()
    if root.resolve() not in pack_dir.parents:
        raise SystemExit(f"{name}: destino fora do repositorio: {pack_dir}")
    public_resolved = public.resolve()
    if (public_resolved == pack_dir or pack_dir in public_resolved.parents
            or public_resolved in pack_dir.parents):
        raise SystemExit(f"{name}: origem e destino se sobrepoem: {public} -> {pack_dir}")
    target = pack_dir / "config" / "ftbquests"

    if not execute:
        print(f"{name}: [dry-run] copiaria {public} -> {target}"
              + (f", com backup de {pack_dir}" if pack_dir.exists() else ""))
        if pack.get("merge", True):
            sources = [Path(pack["private"]).expanduser()] if pack.get("private") else []
            sources += [Path(p).expanduser() for p in pack.get("fallbacks", [])]
            print(f"{name}: [dry-run] mesclaria textos de {sources}")
        return

    backup = None
    if pack_dir.exists():
        stamp = datetime.now().strftime("%Y%m%d-%H%M%S")
        backup = pack_dir.with_name(f"{pack_dir.name}.backup-{stamp}")
        if backup.exists():
            raise SystemExit(f"{name}: backup ja existe, abortando: {backup}")
        shutil.move(str(pack_dir), str(backup))
        print(f"{name}: backup criado em {backup}")
    try:
        shutil.copytree(public, target)
    except Exception:
        # Never leave the pack missing: drop the partial copy and put the
        # backup back where it was.
        shutil.rmtree(pack_dir, ignore_errors=True)
        if backup is not None:
            shutil.move(str(backup), str(pack_dir))
            print(f"{name}: copia falhou, backup restaurado em {pack_dir}")
        raise
    strip_build_noise(target)

    if pack.get("merge", True):
        sources = [Path(pack["private"]).expanduser()] if pack.get("private") else []
        sources += [Path(p).expanduser() for p in pack.get("fallbacks", [])]
        source_fields = collect_source_fields(sources)
        files, changed = merge_texts(target, source_fields, write=True)
        print(f"{name}: {files} arquivos atualizados, {changed} campos de texto substituidos.")
    else:
        print(f"{name}: copiado como base PT-BR existente.")


def load_packs(args) -> list[dict]:
    if args.config:
        packs = json.loads(Path(args.config).read_text(encoding="utf-8"))
        if not isinstance(packs, list) or not packs:
            raise SystemExit("config deve ser uma lista nao vazia de pacotes")
        return packs
    if not (args.name and args.public):
        raise SystemExit("informe --config ou --name e --public")
    return [{
        "name": args.name,
        "public": args.public,
        "private": args.private,
        "fallbacks": args.fallback,
        "merge": not args.no_merge,
    }]


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--config", help="JSON file with the pack list")
    parser.add_argument("--name", help="pack folder name inside the repository")
    parser.add_argument("--public", help="public ftbquests folder to copy from")
    parser.add_argument("--private", help="private instance ftbquests folder with translations")
    parser.add_argument("--fallback", action="append", default=[],
                        help="extra source folder; repeatable")
    parser.add_argument("--no-merge", action="store_true",
                        help="only copy, without merging translated text")
    parser.add_argument("--root", default=str(ROOT),
                        help="repository root (default: parent of tools/)")
    parser.add_argument("--yes", action="store_true",
                        help="actually write; without it, only prints the plan")
    args = parser.parse_args(argv)
    for pack in load_packs(args):
        process_pack(pack, Path(args.root), execute=args.yes)
    if not args.yes:
        print("Dry-run: nada foi alterado. Rode com --yes para executar.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
