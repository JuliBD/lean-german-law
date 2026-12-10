"""Deterministic XML parser for gesetze-im-internet.de (gii-norm.dtd)."""

from __future__ import annotations

import json
import re
import xml.etree.ElementTree as ET
import zipfile
from pathlib import Path
from typing import Any

from pipeline.citations import extract_citations
from pipeline.registry import StatuteRegistry

# Date patterns inside <ausfertigung-datum> (YYYY-MM-DD) and <standkommentar> (D.M.YYYY)
ISO_DATE_RE = re.compile(r"^(\d{4})-(\d{2})-(\d{2})$")
GERMAN_DATE_RE = re.compile(r"\bv\.\s*(\d{1,2})\.(\d{1,2})\.(\d{4})\b")
BGBL_REF_RE = re.compile(r"\b(?:I|II)\s+(?:Nr\.\s*\d+|\d+(?:,\s*\d+)*)\b")

# <enbez> parsers
PARA_ENBEZ_RE = re.compile(r"^§\s*(\d+[a-z]?)$")
ART_ENBEZ_RE = re.compile(r"^(?:Art\.?|Artikel)\s*(\d+[a-z]?)$")
# Article container in <gliederungsbez> (supports both Arabic "Art 246a" and Roman "Art I", "Artikel II" in Artikelgesetze)
ART_GLIEDERUNG_RE = re.compile(r"^(?:Art\.?|Artikel)\s*(\d+[a-z]?|[IVX]+)$")
ANLAGE_ENBEZ_RE = re.compile(r"^Anlage(?:\s+(.+))?$", re.IGNORECASE)
REPEALED_RANGE_RE = re.compile(
    r"^\(XXXX\)\s*(?:§§|§|Art\.?|Artikel)\s*(\d+[a-z]?)\s*(?:bis|und|u\.|-|–)\s*(\d+[a-z]?)",
    re.IGNORECASE,
)

# Numbered paragraph at start of <P> element: "(1) ...", "(2a) ..."
ABSATZ_RE = re.compile(r"^\s*\((\d+)[a-z]?\)")

REPEALED_MARKERS = (
    "(weggefallen)",
    "weggefallen",
    "(aufgehoben)",
    "aufgehoben",
    "-",
)
PLACEHOLDER_MARKERS = ("(unbesetzt)", "unbesetzt")

PREAMBLE_LABELS = {
    "eingangsformel",
    "präambel",
    "schlussformel",
    "schlußformel",
    "vorwort",
}

# Canonical German drafting phrases for criminal (Strafvorschrift) and administrative-fine (Bußgeldvorschrift) norms
CRIMINAL_SANCTION_RE = re.compile(
    r"\b(?:mit\s+Freiheitsstrafe\s+(?:bis\s+zu|von|nicht\s+unter)[^.]{0,120}\bwird\s+bestraft"
    r"|wird\s+mit\s+Freiheitsstrafe\b"
    r"|wird\s+mit\s+Geldstrafe\s+bestraft\b"
    r"|wird\s+bestraft,\s*wer\b"
    r"|mit\s+Freiheitsstrafe\s+bis\s+zu\s+\S+\s+Jahren?\s+oder\s+mit\s+Geldstrafe\s+wird\s+bestraft)\b",
    re.IGNORECASE,
)
FINE_SANCTION_RE = re.compile(
    r"\bOrdnungswidrig\s+(?:handelt,\s*wer|im\s+Sinne\s+des|im\s+Sinne\s+der)\b",
    re.IGNORECASE,
)


def detect_sanction_kind(title: str, body_text: str) -> str:
    """Classify a live norm as none / criminal / administrativeFine / both."""
    if not body_text:
        return "none"
    is_crim = bool(CRIMINAL_SANCTION_RE.search(body_text))
    is_fine = bool(FINE_SANCTION_RE.search(body_text))
    if is_crim and is_fine:
        return "both"
    if is_crim:
        return "criminal"
    if is_fine:
        return "administrativeFine"
    return "none"


def parse_iso_date(text: str | None) -> dict[str, int] | None:
    if not text:
        return None
    m = ISO_DATE_RE.match(text.strip())
    if not m:
        return None
    return {"year": int(m.group(1)), "month": int(m.group(2)), "day": int(m.group(3))}


def parse_german_date(text: str | None) -> dict[str, int] | None:
    if not text:
        return None
    m = GERMAN_DATE_RE.search(text)
    if not m:
        return None
    return {"day": int(m.group(1)), "month": int(m.group(2)), "year": int(m.group(3))}


def expand_repealed_range(enbez: str) -> list[dict[str, str]]:
    """Expand '(XXXX) §§ 3 bis 6' or '(XXXX) §§ 109b und 109c' into individual NormKey dicts."""
    m = REPEALED_RANGE_RE.match(enbez.strip())
    if not m:
        return []
    kind = "article" if "art" in enbez.lower() else "paragraph"
    start_s, end_s = m.group(1), m.group(2)

    # Pure integer range e.g. 3..6
    if start_s.isdigit() and end_s.isdigit():
        a, b = int(start_s), int(end_s)
        if a <= b and (b - a) <= 200:
            return [{"kind": kind, "label": str(n)} for n in range(a, b + 1)]
        return [{"kind": kind, "label": start_s}, {"kind": kind, "label": end_s}]

    # Same numeric base with letter suffix e.g. 109b..109c
    ms = re.match(r"^(\d+)([a-z])$", start_s)
    me = re.match(r"^(\d+)([a-z])$", end_s)
    if ms and me and ms.group(1) == me.group(1) and ord(ms.group(2)) <= ord(me.group(2)):
        base = ms.group(1)
        return [
            {"kind": kind, "label": f"{base}{chr(c)}"}
            for c in range(ord(ms.group(2)), ord(me.group(2)) + 1)
        ]

    return [{"kind": kind, "label": start_s}, {"kind": kind, "label": end_s}]


def classify_enbez(enbez: str) -> tuple[str, str, list[dict[str, str]]]:
    """Return (NormKind, canonical_label, repealed_members) for an <enbez> string."""
    s = re.sub(r"\s+", " ", enbez.strip())
    low = s.lower()

    if low == "inhaltsübersicht" or low.startswith("inhaltsverzeichnis"):
        return ("toc", s, [])
    if low in PREAMBLE_LABELS:
        return ("preamble", s, [])
    if s.startswith("(XXXX)"):
        members = expand_repealed_range(s)
        m = REPEALED_RANGE_RE.match(s)
        label = f"{m.group(1)}-{m.group(2)}" if m else s
        return ("repealedRange", label, members)

    mp = PARA_ENBEZ_RE.match(s)
    if mp:
        return ("paragraph", mp.group(1), [])

    ma = ART_ENBEZ_RE.match(s)
    if ma:
        return ("article", ma.group(1), [])

    manl = ANLAGE_ENBEZ_RE.match(s)
    if manl:
        return ("annex", (manl.group(1) or "").strip(), [])

    return ("other", s, [])


def _extract_body_paragraphs(norm_el: ET.Element) -> list[str]:
    text_el = norm_el.find("./textdaten/text/Content")
    if text_el is None:
        return []
    paras: list[str] = []
    for p in text_el.findall("P"):
        # Join child XML text nodes with a single space so <DD>...§ 630a,</DD><DT>4.</DT> never glue together
        txt = re.sub(r"\s+", " ", " ".join(p.itertext())).strip()
        if txt:
            paras.append(txt)
    if not paras:
        fallback = re.sub(r"\s+", " ", " ".join(text_el.itertext())).strip()
        if fallback:
            paras.append(fallback)
    return paras


def _detect_norm_status(kind: str, title: str, paras: list[str]) -> str:
    if kind == "repealedRange":
        return "repealed"
    t_low = title.strip().lower()
    body_joined = " ".join(paras).strip().lower()

    if t_low in PLACEHOLDER_MARKERS or body_joined in PLACEHOLDER_MARKERS:
        return "placeholder"
    if t_low in REPEALED_MARKERS or body_joined in REPEALED_MARKERS:
        return "repealed"
    if (not paras) and ("weggefallen" in t_low or "aufgehoben" in t_low):
        return "repealed"
    return "inForce"


def _count_absaetze(paras: list[str]) -> tuple[int, int]:
    """Return (absatz_count, max_absatz_number) for explicitly numbered (1), (2), ... paragraphs."""
    count = 0
    max_num = 0
    for p in paras:
        m = ABSATZ_RE.match(p)
        if m:
            num = int(m.group(1))
            count += 1
            if num > max_num:
                max_num = num
    return count, max_num


def read_xml_from_zip(zip_path: Path) -> ET.Element:
    with zipfile.ZipFile(zip_path, "r") as zf:
        xml_names = [n for n in zf.namelist() if n.lower().endswith(".xml")]
        if not xml_names:
            raise ValueError(f"No .xml file inside {zip_path}")
        raw = zf.read(xml_names[0])
    return ET.fromstring(raw)


def parse_statute_header(slug: str, root: ET.Element) -> tuple[str, str, str]:
    """Quick header scan returning (slug, jurabk, amtabk) to populate the global registry."""
    norms = root.findall("norm")
    if not norms:
        return (slug, slug.upper(), "")
    md = norms[0].find("metadaten")
    if md is None:
        return (slug, slug.upper(), "")
    jurabk = (md.findtext("jurabk") or slug.upper()).strip()
    amtabk = (md.findtext("amtabk") or "").strip()
    return (slug, jurabk, amtabk)


def parse_statute_xml(
    slug: str,
    root: ET.Element,
    registry: StatuteRegistry,
) -> dict[str, Any]:
    """Parse a gesetze-im-internet.de <dokumente> XML tree into a Lean-compatible Statute dict."""
    build_date = (root.attrib.get("builddate") or "").strip()
    doknr = (root.attrib.get("doknr") or "").strip()
    norm_els = root.findall("norm")

    jurabk = slug.upper()
    amtabk = ""
    langue = ""
    ausfertigung: dict[str, int] | None = None
    fundstelle = ""
    standangaben: list[dict[str, Any]] = []

    if norm_els:
        md0 = norm_els[0].find("metadaten")
        if md0 is not None:
            jurabk = (md0.findtext("jurabk") or jurabk).strip()
            amtabk = (md0.findtext("amtabk") or "").strip()
            langue = re.sub(r"\s+", " ", (md0.findtext("langue") or "")).strip()
            ausfertigung = parse_iso_date(md0.findtext("ausfertigung-datum"))

            fs = md0.find("fundstelle")
            if fs is not None:
                per = (fs.findtext("periodikum") or "").strip()
                zit = (fs.findtext("zitstelle") or "").strip()
                fundstelle = f"{per} {zit}".strip()

            for st in md0.findall("standangabe"):
                st_typ = (st.findtext("standtyp") or "").strip()
                st_kom = re.sub(r"\s+", " ", (st.findtext("standkommentar") or "")).strip()
                st_low = st_kom.lower()
                bgbl_m = BGBL_REF_RE.search(st_kom)
                standangaben.append(
                    {
                        "standtyp": st_typ,
                        "kommentar": st_kom,
                        "date": parse_german_date(st_kom),
                        "bgblRef": bgbl_m.group(0) if bgbl_m else None,
                        "isUnexecutable": ("nicht ausführbar" in st_low) or ("gegenstandslos" in st_low),
                        "isPendingDoc": "dokumentarisch noch nicht abschließend bearbeitet" in st_low,
                    }
                )

    # Collect existing explicit <enbez> article labels so Gliederung containers never duplicate them
    explicit_article_labels: set[str] = set()
    for norm_el in norm_els[1:]:
        md = norm_el.find("metadaten")
        if md is None:
            continue
        en = (md.findtext("enbez") or "").strip()
        ma = ART_ENBEZ_RE.match(en)
        if ma:
            explicit_article_labels.add(ma.group(1))

    # First pass over norms: collect hierarchy nodes, norm structure, and which NormKinds exist
    hierarchy: list[dict[str, str]] = []
    seen_hierarchy: set[str] = set()
    raw_norms: list[tuple[dict[str, Any], str, str | None]] = []
    statute_kinds: set[str] = set()
    current_gliederung: str | None = None
    current_article_scope: str | None = None      # e.g. "Art 246a" or "Art I"
    current_article_kz: str | None = None         # kennzahl prefix of the active Article container
    seen_article_containers: set[str] = set()
    scoped_para_labels: set[str] = set()

    for norm_el in norm_els[1:]:
        md = norm_el.find("metadaten")
        if md is None:
            continue

        glied = md.find("gliederungseinheit")
        if glied is not None:
            kz = (glied.findtext("gliederungskennzahl") or "").strip()
            bez = re.sub(r"\s+", " ", (glied.findtext("gliederungsbez") or "")).strip()
            gtitel = re.sub(r"\s+", " ", (glied.findtext("gliederungstitel") or "")).strip()
            if kz:
                current_gliederung = kz
                if kz not in seen_hierarchy:
                    seen_hierarchy.add(kz)
                    hierarchy.append({"kennzahl": kz, "bez": bez, "titel": gtitel})

            # Detect Article-level Gliederungseinheit containers (common in Einführungsgesetze like EGBGB
            # and omnibus Artikelgesetze like BesVNG: "Art 246a", "Art I", "Art II")
            m_art_g = ART_GLIEDERUNG_RE.match(bez)
            if m_art_g:
                art_label = m_art_g.group(1)
                current_article_scope = f"Art {art_label}"
                current_article_kz = kz or None
                statute_kinds.add("article")
                if art_label not in seen_article_containers and art_label not in explicit_article_labels:
                    seen_article_containers.add(art_label)
                    g_doknr = (norm_el.attrib.get("doknr") or "").strip()
                    g_status = "repealed" if "(weggefallen)" in gtitel.lower() else "inForce"
                    raw_norms.append(
                        (
                            {
                                "doknr": g_doknr,
                                "designator": {
                                    "kind": "article",
                                    "label": art_label,
                                    "raw": bez,
                                },
                                "title": gtitel,
                                "status": g_status,
                                "sanctionKind": "none",
                                "gliederungKennzahl": current_gliederung,
                                "absatzCount": 0,
                                "maxAbsatz": 0,
                                "repealedMembers": [],
                                "refs": [],
                            },
                            "",
                            None,
                        )
                    )
            elif current_article_kz is not None and kz and kz.startswith(current_article_kz) and len(kz) > len(current_article_kz):
                # Nested sub-section inside an active Article container (e.g., "Abschnitt 1" inside "Art II" in BesVNG)
                pass
            else:
                current_article_scope = None
                current_article_kz = None

        enbez = (md.findtext("enbez") or "").strip()
        if not enbez:
            continue

        norm_doknr = (norm_el.attrib.get("doknr") or "").strip()
        titel_el = md.find("titel")
        title = re.sub(r"\s+", " ", " ".join(titel_el.itertext())).strip() if titel_el is not None else ""

        kind, label, repealed_members = classify_enbez(enbez)
        if kind in ("paragraph", "article"):
            statute_kinds.add(kind)
        elif kind == "repealedRange" and repealed_members:
            statute_kinds.add(repealed_members[0]["kind"])

        # In Einführungsgesetze (e.g. EGBGB), § 1 inside Art 246a is distinct from § 1 inside Art 247:
        # scope paragraph labels under their enclosing Article container to preserve uniqueness.
        effective_label = label
        effective_raw = enbez
        norm_article_scope: str | None = None
        if kind == "paragraph" and current_article_scope is not None:
            effective_label = f"{current_article_scope} § {label}"
            effective_raw = f"{current_article_scope} {enbez}"
            norm_article_scope = current_article_scope
            scoped_para_labels.add(effective_label)

        paras = _extract_body_paragraphs(norm_el)
        status = _detect_norm_status(kind, title, paras)
        abs_count, max_abs = _count_absaetze(paras)
        body_text = "\n".join(paras) if (status == "inForce" and kind != "toc") else ""
        sanction_kind = detect_sanction_kind(title, body_text) if status == "inForce" else "none"

        norm_dict: dict[str, Any] = {
            "doknr": norm_doknr,
            "designator": {
                "kind": kind,
                "label": effective_label,
                "raw": effective_raw,
            },
            "title": title,
            "status": status,
            "sanctionKind": sanction_kind,
            "gliederungKennzahl": current_gliederung,
            "absatzCount": abs_count,
            "maxAbsatz": max_abs,
            "repealedMembers": repealed_members,
            "refs": [],
        }
        raw_norms.append((norm_dict, body_text, norm_article_scope))

    # Second pass: extract cross-references knowing the statute's own NormKinds
    norms_out: list[dict[str, Any]] = []
    for norm_dict, body_text, norm_article_scope in raw_norms:
        if body_text:
            extracted = extract_citations(
                body_text,
                current_jurabk=jurabk,
                statute_kinds=statute_kinds,
                registry=registry,
            )
            refs_list = []
            for r in extracted:
                t_label = r.target_label
                r_end = r.range_end_label
                # Resolve intra-article § references inside Einführungsgesetze (e.g. EGBGB Art 246a § 2 -> § 1)
                if r.scope == "internal" and r.target_kind == "paragraph" and norm_article_scope is not None:
                    scoped = f"{norm_article_scope} § {t_label}"
                    if scoped in scoped_para_labels:
                        t_label = scoped
                    if r_end is not None:
                        scoped_end = f"{norm_article_scope} § {r_end}"
                        if scoped_end in scoped_para_labels:
                            r_end = scoped_end
                refs_list.append(
                    {
                        "rawText": r.raw_text,
                        "scope": r.scope,
                        "targetStatute": r.target_statute,
                        "targetKey": {"kind": r.target_kind, "label": t_label},
                        "rangeEndKey": (
                            {"kind": r.target_kind, "label": r_end}
                            if r_end is not None
                            else None
                        ),
                        "absatz": r.absatz,
                        "satz": r.satz,
                        "modality": r.modality,
                    }
                )
            norm_dict["refs"] = refs_list
        norms_out.append(norm_dict)

    return {
        "slug": slug,
        "doknr": doknr,
        "jurabk": jurabk,
        "amtabk": amtabk,
        "langue": langue,
        "buildDate": build_date,
        "ausfertigungDatum": ausfertigung,
        "fundstelle": fundstelle,
        "standangaben": standangaben,
        "hierarchy": hierarchy,
        "norms": norms_out,
    }


def save_parsed_statute(statute: dict[str, Any], out_dir: Path) -> Path:
    out_dir.mkdir(parents=True, exist_ok=True)
    out_path = out_dir / f"{statute['slug']}.json"
    out_path.write_text(json.dumps(statute, ensure_ascii=False, indent=2), encoding="utf-8")
    return out_path
