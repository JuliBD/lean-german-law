"""Generate compilable Lean 4 statute modules from parsed German federal statutes."""

from __future__ import annotations

import re
from pathlib import Path
from typing import Any

CHUNK_SIZE = 60


def lean_str(s: str) -> str:
    """Escape a Python string as a Lean 4 string literal."""
    out = (
        s.replace("\\", "\\\\")
        .replace('"', '\\"')
        .replace("\r", "")
        .replace("\n", "\\n")
        .replace("\t", "\\t")
    )
    return f'"{out}"'


def lean_opt_str(s: str | None) -> str:
    return "none" if s is None else f"(some {lean_str(s)})"


def lean_opt_nat(n: int | None) -> str:
    return "none" if n is None else f"(some {n})"


def lean_bool(b: bool) -> str:
    return "true" if b else "false"


def lean_date(d: dict[str, int] | None) -> str:
    if d is None:
        return "none"
    return f"(some {{ year := {d['year']}, month := {d['month']}, day := {d['day']} }})"


def lean_norm_key(k: dict[str, str]) -> str:
    return f"{{ kind := .{k['kind']}, label := {lean_str(k['label'])} }}"


def lean_opt_norm_key(k: dict[str, str] | None) -> str:
    return "none" if k is None else f"(some {lean_norm_key(k)})"


def lean_ref(r: dict[str, Any]) -> str:
    parts = [
        f"rawText := {lean_str(r['rawText'])}",
        f"scope := .{r['scope']}",
        f"targetStatute := {lean_str(r['targetStatute'])}",
        f"targetKey := {lean_norm_key(r['targetKey'])}",
    ]
    if r.get("rangeEndKey") is not None:
        parts.append(f"rangeEndKey := {lean_opt_norm_key(r['rangeEndKey'])}")
    if r.get("absatz") is not None:
        parts.append(f"absatz := {lean_opt_nat(r['absatz'])}")
    if r.get("satz") is not None:
        parts.append(f"satz := {lean_opt_nat(r['satz'])}")
    if r.get("modality", "unspecified") != "unspecified":
        parts.append(f"modality := .{r['modality']}")
    return "{ " + ", ".join(parts) + " }"


def lean_norm(n: dict[str, Any]) -> str:
    d = n["designator"]
    desig = f"{{ kind := .{d['kind']}, label := {lean_str(d['label'])}, raw := {lean_str(d['raw'])} }}"
    parts = [
        f"doknr := {lean_str(n['doknr'])}",
        f"designator := {desig}",
        f"title := {lean_str(n['title'])}",
        f"status := .{n['status']}",
    ]
    sk = n.get("sanctionKind", "none")
    if sk != "none":
        parts.append(f"sanctionKind := .{sk}")
    if n.get("gliederungKennzahl") is not None:
        parts.append(f"gliederungKennzahl := {lean_opt_str(n['gliederungKennzahl'])}")
    if n.get("absatzCount", 0) != 0:
        parts.append(f"absatzCount := {n['absatzCount']}")
    if n.get("maxAbsatz", 0) != 0:
        parts.append(f"maxAbsatz := {n['maxAbsatz']}")
    members = n.get("repealedMembers") or []
    if members:
        m_str = ", ".join(lean_norm_key(m) for m in members)
        parts.append(f"repealedMembers := #[{m_str}]")
    refs = n.get("refs") or []
    if refs:
        r_str = ", ".join(lean_ref(r) for r in refs)
        parts.append(f"refs := #[{r_str}]")
    return "  { " + ", ".join(parts) + " }"


def lean_hierarchy_node(h: dict[str, str]) -> str:
    return (
        f"  {{ kennzahl := {lean_str(h['kennzahl'])}, "
        f"bez := {lean_str(h['bez'])}, "
        f"titel := {lean_str(h['titel'])} }}"
    )


def lean_amendment(ev: dict[str, Any]) -> str:
    parts = [
        f"standtyp := {lean_str(ev['standtyp'])}",
        f"kommentar := {lean_str(ev['kommentar'])}",
    ]
    if ev.get("date") is not None:
        parts.append(f"date := {lean_date(ev['date'])}")
    if ev.get("bgblRef") is not None:
        parts.append(f"bgblRef := {lean_opt_str(ev['bgblRef'])}")
    if ev.get("isUnexecutable"):
        parts.append("isUnexecutable := true")
    if ev.get("isPendingDoc"):
        parts.append("isPendingDoc := true")
    return "  { " + ", ".join(parts) + " }"


def slug_to_module_name(slug: str) -> str:
    """Convert a gii slug (e.g. 'ao_1977', '1-dm-goldm_nzg', 'bgb') to a valid Lean module name."""
    parts = [p for p in re.split(r"[^A-Za-z0-9]+", slug) if p]
    camel = "".join(p[:1].upper() + p[1:].lower() for p in parts)
    if not camel or not camel[0].isalpha():
        camel = "S" + camel
    return camel


def generate_statute_module(statute: dict[str, Any]) -> tuple[str, str]:
    """Return (ModuleName, lean_source) for a single parsed statute."""
    mod_name = slug_to_module_name(statute["slug"])
    lines: list[str] = [
        "import GermanLaw.Types",
        "",
        "/-",
        f"  Auto-generated Lean 4 representation of: {statute['jurabk']}",
        f"  Title     : {statute['langue']}",
        f"  DokNr     : {statute['doknr']}",
        f"  BuildDate : {statute['buildDate']}",
        f"  Norms     : {len(statute['norms'])} | Hierarchy: {len(statute['hierarchy'])}",
        "-/",
        "",
        f"namespace GermanLaw.Statutes.{mod_name}",
        "",
    ]

    # Emit chunked hierarchy arrays to keep Lean elaboration linear
    hierarchy = statute["hierarchy"]
    h_chunks: list[str] = []
    for idx in range(0, len(hierarchy), CHUNK_SIZE):
        chunk = hierarchy[idx : idx + CHUNK_SIZE]
        cname = f"hierarchy_{idx // CHUNK_SIZE}"
        h_chunks.append(cname)
        lines.append(f"private def {cname} : Array HierarchyNode := #[")
        lines.append(",\n".join(lean_hierarchy_node(h) for h in chunk))
        lines.append("]")
        lines.append("")

    # Emit chunked norms arrays (prevents maxRecDepth / slow elaboration on BGB/EStG/ZPO)
    norms = statute["norms"]
    n_chunks: list[str] = []
    for idx in range(0, len(norms), CHUNK_SIZE):
        chunk = norms[idx : idx + CHUNK_SIZE]
        cname = f"norms_{idx // CHUNK_SIZE}"
        n_chunks.append(cname)
        lines.append(f"private def {cname} : Array Norm := #[")
        lines.append(",\n".join(lean_norm(n) for n in chunk))
        lines.append("]")
        lines.append("")

    # Emit standangaben
    stand = statute["standangaben"]
    lines.append("private def standangabenData : Array AmendmentEvent := #[")
    if stand:
        lines.append(",\n".join(lean_amendment(ev) for ev in stand))
    lines.append("]")
    lines.append("")

    h_expr = (
        "#[]"
        if not h_chunks
        else h_chunks[0]
        if len(h_chunks) == 1
        else f"#[{', '.join(h_chunks)}].flatten"
    )
    n_expr = (
        "#[]"
        if not n_chunks
        else n_chunks[0]
        if len(n_chunks) == 1
        else f"#[{', '.join(n_chunks)}].flatten"
    )

    lines.extend(
        [
            "def statute : Statute := {",
            f"  slug := {lean_str(statute['slug'])}",
            f"  doknr := {lean_str(statute['doknr'])}",
            f"  jurabk := {lean_str(statute['jurabk'])}",
            f"  amtabk := {lean_str(statute.get('amtabk', ''))}",
            f"  langue := {lean_str(statute['langue'])}",
            f"  buildDate := {lean_str(statute.get('buildDate', ''))}",
            f"  ausfertigungDatum := {lean_date(statute.get('ausfertigungDatum'))}",
            f"  fundstelle := {lean_str(statute.get('fundstelle', ''))}",
            "  standangaben := standangabenData",
            f"  hierarchy := {h_expr}",
            f"  norms := {n_expr}",
            "}",
            "",
            f"end GermanLaw.Statutes.{mod_name}",
            "",
        ]
    )

    return mod_name, "\n".join(lines)


def write_lean_corpus(
    statutes: list[dict[str, Any]],
    project_root: Path,
) -> list[str]:
    """Emit GermanLaw/Statutes/*.lean, GermanLaw/Statutes.lean, and GermanLaw/CorpusData.lean."""
    statutes_dir = project_root / "GermanLaw" / "Statutes"
    statutes_dir.mkdir(parents=True, exist_ok=True)

    # Remove stale generated statute files so deletions stay clean
    for old_file in statutes_dir.glob("*.lean"):
        old_file.unlink()

    used_names: dict[str, int] = {}
    generated_modules: list[str] = []

    for st in sorted(statutes, key=lambda x: x["slug"]):
        mod_name, src = generate_statute_module(st)
        if mod_name in used_names:
            used_names[mod_name] += 1
            dedup = f"{mod_name}_{used_names[mod_name]}"
            src = src.replace(f"GermanLaw.Statutes.{mod_name}", f"GermanLaw.Statutes.{dedup}")
            mod_name = dedup
        else:
            used_names[mod_name] = 1

        (statutes_dir / f"{mod_name}.lean").write_text(src, encoding="utf-8")
        generated_modules.append(mod_name)

    # Barrel module GermanLaw/Statutes.lean
    barrel_lines = [
        "-- Auto-generated barrel module importing compiled German federal statutes.",
        *[f"import GermanLaw.Statutes.{m}" for m in generated_modules],
        "",
    ]
    (project_root / "GermanLaw" / "Statutes.lean").write_text(
        "\n".join(barrel_lines), encoding="utf-8"
    )

    # Corpus registry GermanLaw/CorpusData.lean
    corpus_lines = [
        "import GermanLaw.Types",
        "import GermanLaw.Statutes",
        "",
        "-- Auto-generated compiled statute registry.",
        "",
        "namespace GermanLaw",
        "",
        "def compiledStatutes : Array Statute := #[",
        ",\n".join(f"  GermanLaw.Statutes.{m}.statute" for m in generated_modules),
        "]",
        "",
        "end GermanLaw",
        "",
    ]
    (project_root / "GermanLaw" / "CorpusData.lean").write_text(
        "\n".join(corpus_lines), encoding="utf-8"
    )

    return generated_modules
