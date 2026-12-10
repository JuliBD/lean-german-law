"""High-precision German statutory cross-reference (Verweisungen) extractor."""

from __future__ import annotations

import re
from dataclasses import dataclass

from pipeline.registry import StatuteRegistry

# Single norm number e.g. "280", "312g", "109b"
_NORM_NUM = r"\d+[a-z]?"
# List-tail norm number: avoid matching numbered list items like ", 4. Verträge"
_LIST_NORM_NUM = r"\d+[a-z]?(?!\.\s*[A-ZÄÖÜ])"

# Flexible German subdivision tail:
# Matches arbitrary chains of Abs./Absatz, Satz/S., Nr./Nummer, Buchst./Buchstabe,
# Halbsatz, Alternative, Fall, including "und"/"oder"/"bis" compounds such as:
#   - "Abs. 1 Satz 1 oder Abs. 7"
#   - "Absatz 2 und 3"
#   - "Satz 2"
#   - "Nr. 1 oder 1a"
#   - "Absatz 1 Nummer 1 Buchstabe a Doppelbuchstabe aa"
_SUBDIV_ATOM = (
    r"(?:"
    r"(?:Abs\.|Absatz)\s+\d+[a-z]?(?:\s*(?:,|und|oder|bis|–|-)\s*\d+[a-z]?)*"
    r"|(?:Satz|S\.)\s+\d+(?:\s*(?:,|und|oder|bis|–|-)\s*\d+)*"
    r"|(?:Nr\.|Nummer)\s+\d+[a-z]?(?:\s*(?:,|und|oder|bis|–|-)\s*\d+[a-z]?)*"
    r"|(?:Doppelbuchst\.|Doppelbuchstabe|Buchst\.|Buchstabe)\s+[a-z]{1,2}(?:\s*(?:,|und|oder|bis|–|-)\s*[a-z]{1,2})*"
    r"|(?:Halbsatz|Alternative|Alt\.|Fall)\s+\d+"
    r")"
)
_SUBDIV_CHAIN = r"(?P<subdiv>(?:\s+" + _SUBDIV_ATOM + r"(?:\s*(?:,|und|oder)?\s+" + _SUBDIV_ATOM + r")*)?)"

# Captures:
#   - compound Einführungsgesetz norm: Artikel 246a § 1 Abs. 1 / Art. 247 §§ 6 bis 13
#   - single:  § 280 Abs. 1 Satz 2
#   - plural range: §§ 186 bis 193
#   - plural list:  §§ 1, 2 und 3
#   - mixed list + trailing range: §§ 747, 748, 778, 779, 781 bis 784
#   - article: Art. 20 Abs. 3 / Artikel 14 Absatz 3 / Artikel 1 bis 19
CITATION_RE = re.compile(
    r"(?:(?P<art_scope>(?:Artikel|Art\.)\s+\d+[a-z]?)\s+)?"
    r"(?P<prefix>§§|§|Artikel|Art\.)\s+"
    r"(?P<first>" + _NORM_NUM + r")"
    r"(?P<list_tail>(?:\s*,\s+" + _LIST_NORM_NUM + r")*(?:\s+(?:und|oder|u\.)\s+" + _LIST_NORM_NUM + r")?)"
    r"(?:\s+(?:bis|–|-)\s+(?P<range_end>" + _NORM_NUM + r"))?"
    + _SUBDIV_CHAIN,
)

# Extract the first simple Abs. N and Satz M from a subdivision tail (only when not compound "Abs. 2 und 3")
FIRST_ABSATZ_RE = re.compile(r"\b(?:Abs\.|Absatz)\s+(\d+)[a-z]?\b")
FIRST_SATZ_RE = re.compile(r"\b(?:Satz|S\.)\s+(\d+)\b")

# Explicit internal qualifiers following a citation
INTERNAL_QUALIFIER_RE = re.compile(
    r"^\s*(?:dieses\s+(?:Gesetzes|Gesetzbuch(?:es|s)|Grundgesetzes|Buches|Abschnitts|Teils)|"
    r"dieser\s+(?:Verordnung|Ordnung))\b",
    re.IGNORECASE,
)

# External non-German / EU / treaty / ad-hoc amending statute cues following a citation
EXTERNAL_NON_FEDERAL_RE = re.compile(
    r"^\s*(?:"
    r"der\s+(?:Verordnung|Richtlinie|Charta|Konvention|Entscheidung|Empfehlung)\s*\(?(?:EU|EG|EWG|Euratom)\b|"
    r"der\s+(?:Europäischen|EMRK|DSGVO|GRCh)\b|"
    r"des\s+(?:Vertrags|Vertrages|Übereinkommens|Abkommens|Protokolls|Statuts)\b|"
    r"des\s+Gesetzes\s+(?:vom|v\.|zur|zum|über|betreffend|gegen)\b|"
    r"der\s+Verordnung\s+(?:vom|v\.|zur|zum|über)\b|"
    r"des\s+(?:Ersten|Zweiten|Dritten|Vierten|Fünften|Sechsten|Siebten|Achten|Neunten|Zehnten|Elften|Zwölften|Dreizehnten|Vierzehnten)\s+Gesetzes\b|"
    r"(?:EU|EG|EWG|EMRK|AEUV|EUV|DSGVO|GRCh|CISG|UN-Kaufrecht)\b"
    r")",
    re.IGNORECASE,
)

# Generic German statutory genitive noun phrase (e.g., "des Baugesetzbuchs", "der Handwerksordnung")
GENERIC_EXTERNAL_GENITIVE_RE = re.compile(
    r"^\s*(?:des|der)\s+(?:[A-ZÄÖÜ][A-Za-zÄÖÜäöüß\-]+\s+){0,4}"
    r"[A-ZÄÖÜ][A-Za-zÄÖÜäöüß\-]*(?:gesetzes|gesetzbuch(?:es|s)|verordnung|ordnung|statuts|satzung|vertrags|vertrages|buchs|buches)\b"
)

# Candidate statute abbreviation right after citation: e.g. "BGB", "StGB", "VwVfG", "SGB V", "SGB XII", "AO"
TRAILING_ABBR_RE = re.compile(
    r"^\s*(?:des\s+|der\s+)?"
    r"(?P<abbr>SGB\s+(?:XIV|XIII|XII|XI|X|IX|VIII|VII|VI|V|IV|III|II|I|\d{1,2})|"
    r"[A-ZÄÖÜ][A-Za-zÄÖÜäöüß0-9\-]{1,18})"
)

# Connector between chained citations that share a trailing external statute, e.g.
#   "§ 53 Abs. 1 Satz 1 oder § 53b ... des KWG"
#   "§§ 1958, 1960 Absatz 3, § 1961 des Bürgerlichen Gesetzbuchs"
CHAIN_CONNECTOR_RE = re.compile(
    r"^\s*(?:,|;|und|oder|sowie|bis|in\s+Verbindung\s+mit|i\.\s*V\.\s*m\.|auch\s+in\s+Verbindung\s+mit)\s*$",
    re.IGNORECASE,
)

DYNAMIC_CUE_RE = re.compile(r"in\s+der\s+jeweils\s+geltenden\s+Fassung", re.IGNORECASE)
STATIC_CUE_RE = re.compile(
    r"in\s+der\s+(?:Fassung\s+(?:vom|v\.|der\s+Bekanntmachung)|(?:bis|vor|am|ab)\s+(?:zum\s+|dem\s+)?\d{1,2}\.\s*[A-Za-zÄÖÜäöüß0-9.]+\s*\d{4}\s+geltenden\s+Fassung|bisherigen\s+Fassung)",
    re.IGNORECASE,
)

# Short-form SGB cross-book references used inside SGB I–XIV ("des Fünften Buches", "des Zwölften Buches")
SGB_SHORT_BOOK_PATTERNS: tuple[tuple[re.Pattern[str], str], ...] = (
    (re.compile(r"des\s+Ersten\s+Buch(?:es|s)\b", re.IGNORECASE), "SGB 1"),
    (re.compile(r"des\s+Zweiten\s+Buch(?:es|s)\b", re.IGNORECASE), "SGB 2"),
    (re.compile(r"des\s+Dritten\s+Buch(?:es|s)\b", re.IGNORECASE), "SGB 3"),
    (re.compile(r"des\s+Vierten\s+Buch(?:es|s)\b", re.IGNORECASE), "SGB 4"),
    (re.compile(r"des\s+Fünften\s+Buch(?:es|s)\b", re.IGNORECASE), "SGB 5"),
    (re.compile(r"des\s+Sechsten\s+Buch(?:es|s)\b", re.IGNORECASE), "SGB 6"),
    (re.compile(r"des\s+Siebten\s+Buch(?:es|s)\b", re.IGNORECASE), "SGB 7"),
    (re.compile(r"des\s+Achten\s+Buch(?:es|s)\b", re.IGNORECASE), "SGB 8"),
    (re.compile(r"des\s+Neunten\s+Buch(?:es|s)\b", re.IGNORECASE), "SGB 9 2018"),
    (re.compile(r"des\s+Zehnten\s+Buch(?:es|s)\b", re.IGNORECASE), "SGB 10"),
    (re.compile(r"des\s+Elften\s+Buch(?:es|s)\b", re.IGNORECASE), "SGB 11"),
    (re.compile(r"des\s+Zwölften\s+Buch(?:es|s)\b", re.IGNORECASE), "SGB 12"),
    (re.compile(r"des\s+Vierzehnten\s+Buch(?:es|s)\b", re.IGNORECASE), "SGB 14"),
)

# Catalog-heading statute declarations in German criminal / procedural / regulatory lists, e.g.:
#   "1. aus dem Strafgesetzbuch: a) ... §§ 109d bis 109h ..."
#   "2. aus der Abgabenordnung: ..."
#   "3. aus dem Betäubungsmittelgesetz: ..."
CATALOG_HEADING_PATTERNS: tuple[tuple[re.Pattern[str], str], ...] = (
    (re.compile(r"\baus\s+dem\s+Strafgesetzbuch\s*:", re.IGNORECASE), "StGB"),
    (re.compile(r"\baus\s+der\s+Abgabenordnung\s*:", re.IGNORECASE), "AO 1977"),
    (re.compile(r"\baus\s+dem\s+Betäubungsmittelgesetz\s*:", re.IGNORECASE), "BtMG 1981"),
    (re.compile(r"\baus\s+dem\s+Aufenthaltsgesetz\s*:", re.IGNORECASE), "AufenthG 2004"),
    (re.compile(r"\baus\s+dem\s+Asylgesetz\s*:", re.IGNORECASE), "AsylVfG 1992"),
    (re.compile(r"\baus\s+dem\s+Außenwirtschaftsgesetz\s*:", re.IGNORECASE), "AWG 2013"),
    (re.compile(r"\baus\s+dem\s+Waffengesetz\s*:", re.IGNORECASE), "WaffG 2002"),
    (re.compile(r"\baus\s+dem\s+Kriegswaffenkontrollgesetz\s*:", re.IGNORECASE), "KrWaffKontrG"),
    (re.compile(r"\baus\s+dem\s+Völkerstrafgesetzbuch\s*:", re.IGNORECASE), "VStGB"),
    (re.compile(r"\baus\s+dem\s+Gesetz\s+gegen\s+den\s+unlauteren\s+Wettbewerb\s*:", re.IGNORECASE), "UWG 2004"),
    (re.compile(r"\baus\s+dem\s+Wertpapierhandelsgesetz\s*:", re.IGNORECASE), "WpHG"),
    (re.compile(r"\baus\s+dem\s+Kreditwesengesetz\s*:", re.IGNORECASE), "KredWG"),
    (re.compile(r"\baus\s+dem\s+Arzneimittelgesetz\s*:", re.IGNORECASE), "AMG 1976"),
    (re.compile(r"\baus\s+dem\s+Sprengstoffgesetz\s*:", re.IGNORECASE), "SprengG 1976"),
    (re.compile(r"\baus\s+dem\s+Bürgerlichen\s+Gesetzbuch\s*:", re.IGNORECASE), "BGB"),
    (re.compile(r"\baus\s+dem\s+Handelsgesetzbuch\s*:", re.IGNORECASE), "HGB"),
    (re.compile(r"\baus\s+der\s+Insolvenzordnung\s*:", re.IGNORECASE), "InsO"),
    (re.compile(r"\baus\s+der\s+Zivilprozessordnung\s*:", re.IGNORECASE), "ZPO"),
)
# Generic catalog heading terminator for an unlisted external statute ("aus dem <X>gesetz:")
GENERIC_CATALOG_HEADING_RE = re.compile(
    r"\baus\s+(?:dem|der)\s+(?:[A-ZÄÖÜ][A-Za-zÄÖÜäöüß\-]+\s+){0,4}"
    r"[A-ZÄÖÜ][A-Za-zÄÖÜäöüß\-]*(?:gesetz|gesetzbuch|verordnung|ordnung)\s*:"
)

PRECEDING_AMENDMENT_CUE_RE = re.compile(
    r"(?:durch|geändert\s+durch|eingefügt\s+durch|aufgehoben\s+durch|neugefasst\s+durch)\s*$",
    re.IGNORECASE,
)


@dataclass
class ExtractedRef:
    raw_text: str
    scope: str  # "internal" | "external" | "externalKnownUnloaded" | "unknownStatute"
    target_statute: str
    target_kind: str  # "paragraph" | "article"
    target_label: str
    range_end_label: str | None = None
    absatz: int | None = None
    satz: int | None = None
    modality: str = "unspecified"  # "unspecified" | "dynamic" | "staticRef"


@dataclass
class _RawMatchInfo:
    match: re.Match[str]
    target_kind: str
    scope: str
    target_statute: str
    explicit_qualifier: bool
    tail_len: int


def _detect_modality(after_text: str) -> str:
    window = after_text[:120]
    if DYNAMIC_CUE_RE.search(window):
        return "dynamic"
    if STATIC_CUE_RE.search(window):
        return "staticRef"
    return "unspecified"


def _classify_target(
    after_text: str,
    before_text: str,
    current_jurabk: str,
    target_kind: str,
    statute_has_kind: bool,
    registry: StatuteRegistry,
) -> tuple[str, str, int, bool]:
    """
    Determine (scope, target_statute, consumed_tail_len, has_explicit_qualifier).
    """
    # 1. Explicit internal qualifier ("dieses Gesetzes")
    m_int = INTERNAL_QUALIFIER_RE.match(after_text)
    if m_int:
        return ("internal", current_jurabk, m_int.end(), True)

    # 2. Known genitive statute title ("des Bürgerlichen Gesetzbuchs", "des Gesetzes über das Kreditwesen")
    after_stripped = after_text.lstrip()
    leading_ws = len(after_text) - len(after_stripped)
    gen = registry.resolve_genitive_prefix(after_stripped)
    if gen is not None:
        canon, end_pos = gen
        if canon.upper() == current_jurabk.upper():
            return ("internal", current_jurabk, leading_ws + end_pos, True)
        scope = "external" if registry.is_loaded(canon) else "externalKnownUnloaded"
        return (scope, canon, leading_ws + end_pos, True)

    # 2b. Short-form SGB cross-book reference inside SGB I–XIV ("des Fünften Buches" -> SGB 5)
    if current_jurabk.upper().startswith("SGB "):
        for pat, canon in SGB_SHORT_BOOK_PATTERNS:
            m_sgb = pat.match(after_stripped)
            if m_sgb:
                resolved = registry.resolve_abbr(canon) or canon
                if resolved.upper() == current_jurabk.upper():
                    return ("internal", current_jurabk, leading_ws + m_sgb.end(), True)
                scope = "external" if registry.is_loaded(resolved) else "externalKnownUnloaded"
                return (scope, resolved, leading_ws + m_sgb.end(), True)

    # 3. Explicitly non-federal / EU / treaty / ad-hoc amending-act citation
    if EXTERNAL_NON_FEDERAL_RE.match(after_text):
        return ("unknownStatute", "", 0, True)

    # 4. Preceding amendment phrase ("geändert durch Artikel 1 ...")
    if target_kind == "article" and PRECEDING_AMENDMENT_CUE_RE.search(before_text[-40:]):
        return ("unknownStatute", "", 0, True)

    # 5. Trailing statute abbreviation ("BGB", "StGB", "VwVfG", "SGB X", etc.)
    m_abbr = TRAILING_ABBR_RE.match(after_text)
    if m_abbr:
        cand = m_abbr.group("abbr")
        resolved = registry.resolve_abbr(cand)
        if resolved is not None:
            if resolved.upper() == current_jurabk.upper():
                return ("internal", current_jurabk, m_abbr.end(), True)
            scope = "external" if registry.is_loaded(resolved) else "externalKnownUnloaded"
            return (scope, resolved, m_abbr.end(), True)

    # 6. Generic external genitive law name ("des Kreditwesengesetzes", "der Handwerksordnung")
    if GENERIC_EXTERNAL_GENITIVE_RE.match(after_text):
        return ("unknownStatute", "", 0, True)

    # 7. Kind mismatch guard: e.g. BGB (§ statute) mentioning "Artikel 2" without statute name
    if not statute_has_kind:
        return ("unknownStatute", "", 0, False)

    return ("internal", current_jurabk, 0, False)


def _find_catalog_spans(text: str, registry: StatuteRegistry) -> list[tuple[int, int, str]]:
    """
    Find (start_pos, end_pos, target_statute_or_empty) spans introduced by catalog headings
    such as '1. aus dem Strafgesetzbuch: ...' within each paragraph line.
    """
    spans: list[tuple[int, int, str]] = []
    offset = 0
    for para in text.split("\n"):
        headings: list[tuple[int, str]] = []
        matched_starts: set[int] = set()
        for pat, canon in CATALOG_HEADING_PATTERNS:
            for m in pat.finditer(para):
                resolved = registry.resolve_abbr(canon) or canon
                headings.append((m.end(), resolved))
                matched_starts.add(m.start())
        for m in GENERIC_CATALOG_HEADING_RE.finditer(para):
            if m.start() not in matched_starts:
                headings.append((m.end(), ""))
        headings.sort(key=lambda x: x[0])
        for idx, (h_end, target) in enumerate(headings):
            span_end = headings[idx + 1][0] if idx + 1 < len(headings) else len(para)
            spans.append((offset + h_end, offset + span_end, target))
        offset += len(para) + 1
    return spans


def extract_citations(
    text: str,
    *,
    current_jurabk: str,
    statute_kinds: set[str],
    registry: StatuteRegistry,
) -> list[ExtractedRef]:
    """Extract normalized German statutory cross-references from provision text."""
    if not text or ("§" not in text and "Art" not in text):
        return []

    catalog_spans = _find_catalog_spans(text, registry)

    def _catalog_target_at(pos: int) -> str | None:
        for s_start, s_end, target in catalog_spans:
            if s_start <= pos < s_end:
                return target
        return None

    raw_matches: list[_RawMatchInfo] = []
    for m in CITATION_RE.finditer(text):
        prefix = m.group("prefix")
        target_kind = "article" if prefix.startswith("Art") else "paragraph"
        before = text[: m.start()]
        after = text[m.end() :]
        scope, target_statute, tail_len, explicit = _classify_target(
            after_text=after,
            before_text=before,
            current_jurabk=current_jurabk,
            target_kind=target_kind,
            statute_has_kind=(target_kind in statute_kinds),
            registry=registry,
        )
        # If unqualified inside a catalog heading ("aus dem Strafgesetzbuch: ..."), inherit the catalog's statute
        if not explicit:
            cat_target = _catalog_target_at(m.start())
            if cat_target is not None:
                if cat_target == "":
                    scope = "unknownStatute"
                    target_statute = ""
                    explicit = True
                elif cat_target.upper() == current_jurabk.upper():
                    scope = "internal"
                    target_statute = current_jurabk
                    explicit = True
                else:
                    scope = "external" if registry.is_loaded(cat_target) else "externalKnownUnloaded"
                    target_statute = cat_target
                    explicit = True

        raw_matches.append(
            _RawMatchInfo(
                match=m,
                target_kind=target_kind,
                scope=scope,
                target_statute=target_statute,
                explicit_qualifier=explicit,
                tail_len=tail_len,
            )
        )

    # Backward propagation across tightly coordinated citation chains:
    # e.g. "§ 53 Abs. 1 Satz 1 oder § 53b Abs. 1 Satz 1 des Gesetzes über das Kreditwesen"
    # or   "§§ 1958, 1960 Absatz 3, § 1961 des Bürgerlichen Gesetzbuchs"
    for i in range(len(raw_matches) - 2, -1, -1):
        curr = raw_matches[i]
        nxt = raw_matches[i + 1]
        if curr.explicit_qualifier or not nxt.explicit_qualifier:
            continue
        if curr.target_kind != nxt.target_kind:
            continue
        between = text[curr.match.end() : nxt.match.start()]
        if CHAIN_CONNECTOR_RE.match(between):
            curr.scope = nxt.scope
            curr.target_statute = nxt.target_statute
            curr.explicit_qualifier = True

    results: list[ExtractedRef] = []
    for info in raw_matches:
        if info.scope == "unknownStatute":
            continue

        m = info.match
        art_scope_raw = m.group("art_scope")
        art_scope_norm: str | None = None
        if art_scope_raw and info.target_kind == "paragraph":
            m_art_num = re.search(r"(\d+[a-z]?)", art_scope_raw)
            if m_art_num:
                art_scope_norm = f"Art {m_art_num.group(1)}"

        def _fmt_label(lbl: str) -> str:
            return f"{art_scope_norm} § {lbl}" if art_scope_norm else lbl

        first = m.group("first")
        list_tail = m.group("list_tail") or ""
        range_end = m.group("range_end")
        subdiv = m.group("subdiv") or ""

        abs_m = FIRST_ABSATZ_RE.search(subdiv)
        satz_m = FIRST_SATZ_RE.search(subdiv)
        absatz = int(abs_m.group(1)) if abs_m else None
        satz = int(satz_m.group(1)) if satz_m else None

        after_full = text[m.end() + info.tail_len :]
        raw_full = text[m.start() : m.end() + info.tail_len].strip()
        modality = _detect_modality(after_full)

        # Parse mixed list + optional trailing range:
        # e.g. "§§ 747, 748, 778, 779, 781 bis 784" -> singles [747, 748, 778, 779] + range (781..784)
        tail_nums = re.findall(_NORM_NUM, list_tail)
        all_nums = [first] + tail_nums

        if range_end:
            # All items before the last are singles; the last item starts the range to range_end
            for item_label in all_nums[:-1]:
                results.append(
                    ExtractedRef(
                        raw_text=raw_full,
                        scope=info.scope,
                        target_statute=info.target_statute,
                        target_kind=info.target_kind,
                        target_label=_fmt_label(item_label),
                        range_end_label=None,
                        absatz=None,
                        satz=None,
                        modality=modality,
                    )
                )
            results.append(
                ExtractedRef(
                    raw_text=raw_full,
                    scope=info.scope,
                    target_statute=info.target_statute,
                    target_kind=info.target_kind,
                    target_label=_fmt_label(all_nums[-1]),
                    range_end_label=_fmt_label(range_end),
                    absatz=absatz,
                    satz=satz,
                    modality=modality,
                )
            )
        elif len(all_nums) > 1:
            for idx, item_label in enumerate(all_nums):
                is_last = idx == len(all_nums) - 1
                results.append(
                    ExtractedRef(
                        raw_text=raw_full,
                        scope=info.scope,
                        target_statute=info.target_statute,
                        target_kind=info.target_kind,
                        target_label=_fmt_label(item_label),
                        range_end_label=None,
                        absatz=absatz if is_last else None,
                        satz=satz if is_last else None,
                        modality=modality,
                    )
                )
        else:
            results.append(
                ExtractedRef(
                    raw_text=raw_full,
                    scope=info.scope,
                    target_statute=info.target_statute,
                    target_kind=info.target_kind,
                    target_label=_fmt_label(first),
                    range_end_label=None,
                    absatz=absatz,
                    satz=satz,
                    modality=modality,
                )
            )

    return results
