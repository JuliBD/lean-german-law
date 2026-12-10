"""Unified CLI for the lean-german-law pipeline."""

from __future__ import annotations

import argparse
import json
import subprocess
import sys
from pathlib import Path
from typing import Sequence

from pipeline.codegen import write_lean_corpus
from pipeline.fetch import CORE_SLUGS, TocEntry, download_statutes, fetch_toc
from pipeline.parser import (
    parse_statute_header,
    parse_statute_xml,
    read_xml_from_zip,
    save_parsed_statute,
)
from pipeline.registry import StatuteRegistry
from pipeline.report import render_markdown_report


def _select_entries(
    toc: list[TocEntry],
    *,
    preset: str | None,
    slugs: list[str] | None,
    all_statutes: bool,
    limit: int | None,
) -> list[TocEntry]:
    by_slug = {e.slug.lower(): e for e in toc}
    if all_statutes:
        chosen = list(toc)
    elif slugs:
        chosen = []
        missing = []
        for s in slugs:
            e = by_slug.get(s.lower())
            if e is None:
                missing.append(s)
            else:
                chosen.append(e)
        if missing:
            print(f"[warn] Slugs not found in gii-toc.xml: {', '.join(missing)}", file=sys.stderr)
    else:
        # Default to 'core' preset
        target_slugs = CORE_SLUGS if (preset in (None, "core")) else CORE_SLUGS
        chosen = [by_slug[s] for s in target_slugs if s in by_slug]
        missing = [s for s in target_slugs if s not in by_slug]
        if missing:
            print(f"[warn] Core slugs not found in gii-toc.xml: {', '.join(missing)}", file=sys.stderr)

    if limit is not None and limit > 0:
        chosen = chosen[:limit]
    return chosen


def cmd_fetch(args: argparse.Namespace, root: Path) -> list[Path]:
    raw_dir = root / "data" / "raw"
    toc = fetch_toc(raw_dir, refresh=args.refresh)
    print(f"Catalog loaded: {len(toc):,} federal statutes in gii-toc.xml")
    selected = _select_entries(
        toc,
        preset=args.preset,
        slugs=args.slugs,
        all_statutes=args.all,
        limit=args.limit,
    )
    print(f"Downloading {len(selected):,} statute archives (workers={args.workers}) ...")
    zips, errors = download_statutes(selected, raw_dir, refresh=args.refresh, workers=args.workers)
    print(f"Downloaded/cached: {len(zips):,} archives | errors: {len(errors)}")
    for slug, err in errors[:10]:
        print(f"  [error] {slug}: {err}", file=sys.stderr)
    return zips


def cmd_parse(args: argparse.Namespace, root: Path) -> list[dict]:
    raw_dir = root / "data" / "raw"
    parsed_dir = root / "data" / "parsed"
    zip_dir = raw_dir / "zips"

    toc = fetch_toc(raw_dir, refresh=False)
    zip_paths = sorted(zip_dir.glob("*.zip"))
    if args.slugs:
        wanted = {s.lower() for s in args.slugs}
        zip_paths = [p for p in zip_paths if p.stem.lower() in wanted]
    if args.limit:
        zip_paths = zip_paths[: args.limit]

    if not zip_paths:
        raise SystemExit(f"No .zip files found in {zip_dir}. Run `fetch` first.")

    # Pass 1 (streaming): scan headers only so DOMs are never held simultaneously in RAM
    headers: list[tuple[str, str, str]] = []
    valid_zips: list[Path] = []
    parse_errors: list[tuple[str, str]] = []
    total = len(zip_paths)

    for idx, zp in enumerate(zip_paths, 1):
        slug = zp.stem
        try:
            xml_root = read_xml_from_zip(zp)
            headers.append(parse_statute_header(slug, xml_root))
            valid_zips.append(zp)
        except Exception as exc:  # noqa: BLE001
            parse_errors.append((slug, str(exc)))
        if total >= 200 and (idx % 1000 == 0 or idx == total):
            print(f"  [parse pass 1/2] {idx:,}/{total:,} headers scanned", flush=True)

    registry = StatuteRegistry.build(toc_entries=toc, loaded_statutes=headers)
    registry.save(parsed_dir / "_registry.json")

    # Pass 2 (streaming): parse full statutes with resolved Verweisungen and write JSON immediately
    parsed_slugs: list[str] = []
    for idx, zp in enumerate(valid_zips, 1):
        slug = zp.stem
        try:
            xml_root = read_xml_from_zip(zp)
            statute = parse_statute_xml(slug, xml_root, registry)
            save_parsed_statute(statute, parsed_dir)
            parsed_slugs.append(statute["slug"])
        except Exception as exc:  # noqa: BLE001
            parse_errors.append((slug, str(exc)))
        if total >= 200 and (idx % 1000 == 0 or idx == total):
            print(f"  [parse pass 2/2] {idx:,}/{len(valid_zips):,} statutes parsed", flush=True)

    (parsed_dir / "_manifest.json").write_text(
        json.dumps(
            {
                "count": len(parsed_slugs),
                "slugs": parsed_slugs,
                "errors": parse_errors,
            },
            ensure_ascii=False,
            indent=2,
        ),
        encoding="utf-8",
    )
    print(f"Parsed {len(parsed_slugs):,} statutes into {parsed_dir} (errors: {len(parse_errors)})")
    return []


def cmd_codegen(args: argparse.Namespace, root: Path) -> list[str]:
    parsed_dir = root / "data" / "parsed"
    json_files = sorted(
        p for p in parsed_dir.glob("*.json") if p.name not in {"_manifest.json", "_registry.json"}
    )
    if args.slugs:
        wanted = {s.lower() for s in args.slugs}
        json_files = [p for p in json_files if p.stem.lower() in wanted]
    if args.limit:
        json_files = json_files[: args.limit]

    if not json_files:
        raise SystemExit(f"No parsed JSON files found in {parsed_dir}. Run `parse` first.")

    statutes = [json.loads(p.read_text(encoding="utf-8")) for p in json_files]
    modules = write_lean_corpus(statutes, root)
    print(f"Generated {len(modules):,} Lean 4 statute modules under GermanLaw/Statutes/")
    return modules


def cmd_audit(args: argparse.Namespace, root: Path) -> None:
    reports_dir = root / "reports"
    reports_dir.mkdir(parents=True, exist_ok=True)
    json_out = reports_dir / "structural_audit.json"
    md_out = reports_dir / "structural_audit.md"

    cmd = ["lake", "exe", "german-law-lint", "--json-out", str(json_out), "--max-print", str(args.max_print)]
    if args.json_dir:
        cmd.extend(["--json-dir", str(args.json_dir)])
    if args.errors_only:
        cmd.append("--errors-only")

    print("Running:", " ".join(cmd))
    subprocess.run(cmd, cwd=root, check=True)
    render_markdown_report(json_out, md_out)
    print(f"Wrote Markdown audit report to {md_out}")


def build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(
        prog="python -m pipeline.cli",
        description="lean-german-law ingestion, Lean 4 codegen, and structural audit pipeline",
    )
    sub = p.add_subparsers(dest="command", required=True)

    def add_selection_flags(sp: argparse.ArgumentParser) -> None:
        sp.add_argument("--preset", choices=["core"], default="core", help="Preset statute set (default: core)")
        sp.add_argument("--slugs", nargs="+", help="Explicit gesetze-im-internet.de slugs (e.g. gg bgb stgb)")
        sp.add_argument("--all", action="store_true", help="Select all ~6,153 federal statutes from gii-toc.xml")
        sp.add_argument("--limit", type=int, default=None, help="Optional cap on number of statutes")

    sp_fetch = sub.add_parser("fetch", help="Download gii-toc.xml and statute xml.zip archives")
    add_selection_flags(sp_fetch)
    sp_fetch.add_argument("--refresh", action="store_true", help="Re-download cached archives")
    sp_fetch.add_argument("--workers", type=int, default=8, help="Parallel download workers")

    sp_parse = sub.add_parser("parse", help="Parse downloaded XML zips into normalized JSON")
    sp_parse.add_argument("--slugs", nargs="+", help="Optional subset of slugs to parse")
    sp_parse.add_argument("--limit", type=int, default=None)

    sp_cg = sub.add_parser("codegen", help="Generate Lean 4 modules from parsed JSON")
    sp_cg.add_argument("--slugs", nargs="+", help="Optional subset of slugs to emit as Lean modules")
    sp_cg.add_argument("--limit", type=int, default=None)

    sp_audit = sub.add_parser("audit", help="Run Lean 4 verifier and generate Markdown + JSON report")
    sp_audit.add_argument("--json-dir", type=Path, default=None, help="Verify parsed JSON directory instead of compiled modules")
    sp_audit.add_argument("--max-print", type=int, default=40)
    sp_audit.add_argument("--errors-only", action="store_true")

    sp_all = sub.add_parser("run", help="End-to-end: fetch -> parse -> codegen -> lake build -> audit")
    add_selection_flags(sp_all)
    sp_all.add_argument("--refresh", action="store_true")
    sp_all.add_argument("--workers", type=int, default=8)
    sp_all.add_argument("--skip-codegen", action="store_true", help="Verify via --json-dir without compiling Lean modules (fast for --all)")
    sp_all.add_argument("--max-print", type=int, default=40)
    sp_all.add_argument("--errors-only", action="store_true")

    return p


def main(argv: Sequence[str] | None = None) -> None:
    parser = build_parser()
    args = parser.parse_args(argv)
    root = Path.cwd()

    if args.command == "fetch":
        cmd_fetch(args, root)
    elif args.command == "parse":
        cmd_parse(args, root)
    elif args.command == "codegen":
        cmd_codegen(args, root)
    elif args.command == "audit":
        cmd_audit(args, root)
    elif args.command == "run":
        cmd_fetch(args, root)
        cmd_parse(args, root)
        if not args.skip_codegen:
            cmd_codegen(args, root)
            print("Building Lean 4 project (`lake build`) ...")
            subprocess.run(["lake", "build"], cwd=root, check=True)
            args.json_dir = None
        else:
            args.json_dir = root / "data" / "parsed"
        cmd_audit(args, root)


if __name__ == "__main__":
    main()
