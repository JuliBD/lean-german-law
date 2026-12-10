"""Canonical German federal statute abbreviation & genitive-title registry."""

from __future__ import annotations

import json
import re
from dataclasses import dataclass, field
from pathlib import Path
from typing import Iterable

from pipeline.fetch import TocEntry


# Curated high-frequency German federal statute aliases (abbreviations & genitive full titles)
# mapped to canonical `jurabk` as used on gesetze-im-internet.de.
CURATED_ABBR_ALIASES: dict[str, str] = {
    "GG": "GG",
    "BGB": "BGB",
    "EGBGB": "BGBEG",
    "BGBEG": "BGBEG",
    "HGB": "HGB",
    "ZPO": "ZPO",
    "GVG": "GVG",
    "StGB": "StGB",
    "StPO": "StPO",
    "VwVfG": "VwVfG",
    "VwGO": "VwGO",
    "BVerfGG": "BVerfGG",
    "AO": "AO 1977",
    "AO 1977": "AO 1977",
    "EStG": "EStG",
    "KStG": "KStG 1977",
    "UStG": "UStG 1980",
    "GewStG": "GewStG",
    "GmbHG": "GmbHG",
    "AktG": "AktG",
    "InsO": "InsO",
    "FamFG": "FamFG",
    "FGO": "FGO",
    "SGG": "SGG",
    "ArbGG": "ArbGG",
    "OWiG": "OWiG 1968",
    "OWiG 1968": "OWiG 1968",
    "JGG": "JGG",
    "GKG": "GKG 2004",
    "RVG": "RVG",
    "BRAO": "BRAO",
    "BeurkG": "BeurkG",
    "GBO": "GBO",
    "WEG": "WoEigG",
    "WoEigG": "WoEigG",
    "UWG": "UWG 2004",
    "GWB": "GWB",
    "UrhG": "UrhG",
    "PatG": "PatG",
    "MarkenG": "MarkenG",
    "BImSchG": "BImSchG",
    "BauGB": "BBauG",
    "BBauG": "BBauG",
    "BDSG": "BDSG 2018",
    "KWG": "KredWG",
    "KredWG": "KredWG",
    "WpHG": "WpHG",
    "VVG": "VVG 2008",
    "VAG": "VAG 2016",
    "StVG": "StVG",
    "StVO": "StVO 2013",
    "AufenthG": "AufenthG 2004",
    "AsylG": "AsylVfG 1992",
    "BPolG": "BGSG 1994",
    "BBG": "BBG 2009",
    "BeamtStG": "BeamtStG",
    "BetrVG": "BetrVG",
    "KSchG": "KSchG",
    "TzBfG": "TzBfG",
    "BUrlG": "BUrlG",
    "MuSchG": "MuSchG 2018",
    "AGG": "AGG",
    "SGB I": "SGB 1",
    "SGB II": "SGB 2",
    "SGB III": "SGB 3",
    "SGB IV": "SGB 4",
    "SGB V": "SGB 5",
    "SGB VI": "SGB 6",
    "SGB VII": "SGB 7",
    "SGB VIII": "SGB 8",
    "SGB IX": "SGB 9 2018",
    "SGB X": "SGB 10",
    "SGB XI": "SGB 11",
    "SGB XII": "SGB 12",
    "SGB XIV": "SGB 14",
    "SGB 1": "SGB 1",
    "SGB 2": "SGB 2",
    "SGB 3": "SGB 3",
    "SGB 4": "SGB 4",
    "SGB 5": "SGB 5",
    "SGB 6": "SGB 6",
    "SGB 7": "SGB 7",
    "SGB 8": "SGB 8",
    "SGB 9": "SGB 9 2018",
    "SGB 10": "SGB 10",
    "SGB 11": "SGB 11",
    "SGB 12": "SGB 12",
    "SGB 14": "SGB 14",
}

# Genitive / prose full-title patterns -> canonical jurabk
GENITIVE_TITLE_PATTERNS: tuple[tuple[re.Pattern[str], str], ...] = (
    (re.compile(r"des\s+Grundgesetzes\b", re.IGNORECASE), "GG"),
    (re.compile(r"des\s+Bundesverfassungsgerichtsgesetzes\b", re.IGNORECASE), "BVerfGG"),
    (re.compile(r"des\s+Bürgerlichen\s+Gesetzbuch(?:es|s)\b", re.IGNORECASE), "BGB"),
    (re.compile(r"des\s+Einführungsgesetzes\s+zum\s+Bürgerlichen\s+Gesetzbuch(?:e|s)?\b", re.IGNORECASE), "BGBEG"),
    (re.compile(r"des\s+Handelsgesetzbuch(?:es|s)\b", re.IGNORECASE), "HGB"),
    (re.compile(r"der\s+Zivilprozessordnung\b", re.IGNORECASE), "ZPO"),
    (re.compile(r"des\s+Gerichtsverfassungsgesetzes\b", re.IGNORECASE), "GVG"),
    (re.compile(r"des\s+Strafgesetzbuch(?:es|s)\b", re.IGNORECASE), "StGB"),
    (re.compile(r"der\s+Strafprozessordnung\b", re.IGNORECASE), "StPO"),
    (re.compile(r"des\s+Verwaltungsverfahrensgesetzes\b", re.IGNORECASE), "VwVfG"),
    (re.compile(r"der\s+Verwaltungsgerichtsordnung\b", re.IGNORECASE), "VwGO"),
    (re.compile(r"der\s+Abgabenordnung\b", re.IGNORECASE), "AO 1977"),
    (re.compile(r"des\s+Einkommensteuergesetzes\b", re.IGNORECASE), "EStG"),
    (re.compile(r"des\s+Körperschaftsteuergesetzes\b", re.IGNORECASE), "KStG 1977"),
    (re.compile(r"des\s+Umsatzsteuergesetzes\b", re.IGNORECASE), "UStG 1980"),
    (re.compile(r"des\s+Gewerbesteuergesetzes\b", re.IGNORECASE), "GewStG"),
    (re.compile(r"des\s+Gesetzes\s+betreffend\s+die\s+Gesellschaften\s+mit\s+beschränkter\s+Haftung\b", re.IGNORECASE), "GmbHG"),
    (re.compile(r"des\s+Aktiengesetzes\b", re.IGNORECASE), "AktG"),
    (re.compile(r"der\s+Insolvenzordnung\b", re.IGNORECASE), "InsO"),
    (re.compile(r"des\s+Gesetzes\s+über\s+das\s+Verfahren\s+in\s+Familiensachen\b", re.IGNORECASE), "FamFG"),
    (re.compile(r"der\s+Finanzgerichtsordnung\b", re.IGNORECASE), "FGO"),
    (re.compile(r"des\s+Sozialgerichtsgesetzes\b", re.IGNORECASE), "SGG"),
    (re.compile(r"des\s+Arbeitsgerichtsgesetzes\b", re.IGNORECASE), "ArbGG"),
    (re.compile(r"des\s+Gesetzes\s+über\s+Ordnungswidrigkeiten\b", re.IGNORECASE), "OWiG 1968"),
    (re.compile(r"des\s+Jugendgerichtsgesetzes\b", re.IGNORECASE), "JGG"),
    (re.compile(r"des\s+Gerichtskostengesetzes\b", re.IGNORECASE), "GKG 2004"),
    (re.compile(r"des\s+Rechtsanwaltsvergütungsgesetzes\b", re.IGNORECASE), "RVG"),
    (re.compile(r"der\s+Grundbuchordnung\b", re.IGNORECASE), "GBO"),
    (re.compile(r"des\s+Baugesetzbuch(?:es|s)\b", re.IGNORECASE), "BBauG"),
    (re.compile(r"des\s+Bundes-Immissionsschutzgesetzes\b", re.IGNORECASE), "BImSchG"),
    (re.compile(r"des\s+Bundesdatenschutzgesetzes\b", re.IGNORECASE), "BDSG 2018"),
    (re.compile(r"des\s+Kreditwesengesetzes\b", re.IGNORECASE), "KredWG"),
    (re.compile(r"des\s+Gesetzes\s+über\s+das\s+Kreditwesen\b", re.IGNORECASE), "KredWG"),
    (re.compile(r"des\s+Wertpapierhandelsgesetzes\b", re.IGNORECASE), "WpHG"),
    (re.compile(r"des\s+Kapitalanlagegesetzbuch(?:es|s)\b", re.IGNORECASE), "KAGB"),
    (re.compile(r"des\s+Telekommunikationsgesetzes\b", re.IGNORECASE), "TKG 2021"),
    (re.compile(r"des\s+Zahlungsdiensteaufsichtsgesetzes\b", re.IGNORECASE), "ZAG 2018"),
    (re.compile(r"des\s+Geldwäschegesetzes\b", re.IGNORECASE), "GwG 2017"),
    (re.compile(r"des\s+Energiewirtschaftsgesetzes\b", re.IGNORECASE), "EnWG 2005"),
    (re.compile(r"des\s+Versicherungsvertragsgesetzes\b", re.IGNORECASE), "VVG 2008"),
    (re.compile(r"des\s+Versicherungsaufsichtsgesetzes\b", re.IGNORECASE), "VAG 2016"),
    (re.compile(r"des\s+Umwandlungsgesetzes\b", re.IGNORECASE), "UmwG 1995"),
    (re.compile(r"des\s+Genossenschaftsgesetzes\b", re.IGNORECASE), "GenG"),
    (re.compile(r"des\s+Gesetzes\s+gegen\s+Wettbewerbsbeschränkungen\b", re.IGNORECASE), "GWB"),
    (re.compile(r"des\s+Gesetzes\s+gegen\s+den\s+unlauteren\s+Wettbewerb\b", re.IGNORECASE), "UWG 2004"),
    (re.compile(r"des\s+Gesetzes\s+über\s+das\s+gerichtliche\s+Verfahren\s+in\s+Landwirtschaftssachen\b", re.IGNORECASE), "LwVG"),
    (re.compile(r"der\s+Strafvollstreckungsordnung\b", re.IGNORECASE), "StVollstrO"),
    (re.compile(r"des\s+Gesetzes\s+über\s+die\s+internationale\s+Rechtshilfe\s+in\s+Strafsachen\b", re.IGNORECASE), "IRG"),
    (re.compile(r"des\s+Betäubungsmittelgesetzes\b", re.IGNORECASE), "BtMG 1981"),
    (re.compile(r"des\s+Waffengesetzes\b", re.IGNORECASE), "WaffG 2002"),
    (re.compile(r"des\s+Außenwirtschaftsgesetzes\b", re.IGNORECASE), "AWG 2013"),
    (re.compile(r"des\s+Bewertungsgesetzes\b", re.IGNORECASE), "BewG"),
    (re.compile(r"des\s+Außensteuergesetzes\b", re.IGNORECASE), "AStG"),
    (re.compile(r"des\s+Erbschaftsteuer-\s+und\s+Schenkungsteuergesetzes\b", re.IGNORECASE), "ErbStG 1974"),
    (re.compile(r"des\s+Umwandlungssteuergesetzes\b", re.IGNORECASE), "UmwStG 2006"),
    (re.compile(r"des\s+Steuerberatungsgesetzes\b", re.IGNORECASE), "StBerG"),
    (re.compile(r"des\s+Bundesmeldegesetzes\b", re.IGNORECASE), "BMG"),
    (re.compile(r"des\s+Personenstandsgesetzes\b", re.IGNORECASE), "PStG"),
    (re.compile(r"des\s+Beamtenstatusgesetzes\b", re.IGNORECASE), "BeamtStG"),
    (re.compile(r"des\s+Bundesbeamtengesetzes\b", re.IGNORECASE), "BBG 2009"),
    (re.compile(r"des\s+Betriebsverfassungsgesetzes\b", re.IGNORECASE), "BetrVG"),
    (re.compile(r"des\s+Urheberrechtsgesetzes\b", re.IGNORECASE), "UrhG"),
    (re.compile(r"des\s+Patentgesetzes\b", re.IGNORECASE), "PatG"),
    (re.compile(r"des\s+Markengesetzes\b", re.IGNORECASE), "MarkenG"),
    (re.compile(r"des\s+Bundeszentralregistergesetzes\b", re.IGNORECASE), "BZRG"),
    (re.compile(r"des\s+Deutschen\s+Richtergesetzes\b", re.IGNORECASE), "DRiG"),
    (re.compile(r"der\s+Bundesrechtsanwaltsordnung\b", re.IGNORECASE), "BRAO"),
    (re.compile(r"der\s+Bundesnotarordnung\b", re.IGNORECASE), "BNotO"),
    (re.compile(r"des\s+Beurkundungsgesetzes\b", re.IGNORECASE), "BeurkG"),
    (re.compile(r"des\s+Rechtspflegergesetzes\b", re.IGNORECASE), "RPflG"),
    (re.compile(r"des\s+Wohnungseigentumsgesetzes\b", re.IGNORECASE), "WoEigG"),
    (re.compile(r"des\s+Zwangsversteigerungsgesetzes\b", re.IGNORECASE), "ZVG"),
    (re.compile(r"des\s+Gesetzes\s+über\s+die\s+Zwangsversteigerung\s+und\s+die\s+Zwangsverwaltung\b", re.IGNORECASE), "ZVG"),
    (re.compile(r"des\s+Gerichtsvollzieherkostengesetzes\b", re.IGNORECASE), "GvKostG"),
    (re.compile(r"des\s+Justizvergütungs-\s+und\s+-entschädigungsgesetzes\b", re.IGNORECASE), "JVEG"),
    (re.compile(r"des\s+Finanzverwaltungsgesetzes\b", re.IGNORECASE), "FVG 1971"),
    (re.compile(r"des\s+Verwaltungs-Vollstreckungsgesetzes\b", re.IGNORECASE), "VwVG"),
    (re.compile(r"des\s+Verwaltungszustellungsgesetzes\b", re.IGNORECASE), "VwZG 2005"),
    (re.compile(r"des\s+Straßenverkehrsgesetzes\b", re.IGNORECASE), "StVG"),
    (re.compile(r"der\s+Straßenverkehrs-Ordnung\b", re.IGNORECASE), "StVO 2013"),
    (re.compile(r"des\s+Aufenthaltsgesetzes\b", re.IGNORECASE), "AufenthG 2004"),
    (re.compile(r"des\s+Ersten\s+Buch(?:es|s)\s+Sozialgesetzbuch\b", re.IGNORECASE), "SGB 1"),
    (re.compile(r"des\s+Zweiten\s+Buch(?:es|s)\s+Sozialgesetzbuch\b", re.IGNORECASE), "SGB 2"),
    (re.compile(r"des\s+Dritten\s+Buch(?:es|s)\s+Sozialgesetzbuch\b", re.IGNORECASE), "SGB 3"),
    (re.compile(r"des\s+Vierten\s+Buch(?:es|s)\s+Sozialgesetzbuch\b", re.IGNORECASE), "SGB 4"),
    (re.compile(r"des\s+Fünften\s+Buch(?:es|s)\s+Sozialgesetzbuch\b", re.IGNORECASE), "SGB 5"),
    (re.compile(r"des\s+Sechsten\s+Buch(?:es|s)\s+Sozialgesetzbuch\b", re.IGNORECASE), "SGB 6"),
    (re.compile(r"des\s+Siebten\s+Buch(?:es|s)\s+Sozialgesetzbuch\b", re.IGNORECASE), "SGB 7"),
    (re.compile(r"des\s+Achten\s+Buch(?:es|s)\s+Sozialgesetzbuch\b", re.IGNORECASE), "SGB 8"),
    (re.compile(r"des\s+Neunten\s+Buch(?:es|s)\s+Sozialgesetzbuch\b", re.IGNORECASE), "SGB 9 2018"),
    (re.compile(r"des\s+Zehnten\s+Buch(?:es|s)\s+Sozialgesetzbuch\b", re.IGNORECASE), "SGB 10"),
    (re.compile(r"des\s+Elften\s+Buch(?:es|s)\s+Sozialgesetzbuch\b", re.IGNORECASE), "SGB 11"),
    (re.compile(r"des\s+Zwölften\s+Buch(?:es|s)\s+Sozialgesetzbuch\b", re.IGNORECASE), "SGB 12"),
    (re.compile(r"des\s+Vierzehnten\s+Buch(?:es|s)\s+Sozialgesetzbuch\b", re.IGNORECASE), "SGB 14"),
)

# Common German capitalized words that look like abbreviations or short tokens
# but must NEVER be mistaken for statute abbreviations.
NON_STATUTE_TOKENS: frozenset[str] = frozenset({
    "ABS", "ABSATZ", "SATZ", "S", "NR", "NUMMER", "BUCHST", "BUCHSTABE",
    "HALBSATZ", "ALT", "ALTERNATIVE", "FALL", "TEIL", "BUCH", "ABSCHNITT",
    "TITEL", "KAPITEL", "ANLAGE", "ANHANG", "ART", "ARTIKEL", "UND", "ODER",
    "BIS", "IN", "IM", "DER", "DIE", "DAS", "DES", "DEM", "DEN", "VOM", "VON",
    "MIT", "NACH", "BEI", "FÜR", "ÜBER", "UNTER", "ZUR", "ZUM", "DIESES",
    "DIESER", "DIESEM", "EUR", "EURO", "DM", "EU", "EG", "EWG", "EWR", "BGBL",
    "BUND", "LAND", "LÄNDER", "GESETZ", "VERORDNUNG", "RICHTLINIE", "VO", "RL",
})


@dataclass
class StatuteRegistry:
    """Maps statute abbreviations, slugs, and aliases to canonical jurabk strings."""

    abbr_to_canonical: dict[str, str] = field(default_factory=dict)
    loaded_canonicals: set[str] = field(default_factory=set)

    @classmethod
    def build(
        cls,
        toc_entries: Iterable[TocEntry] = (),
        loaded_statutes: Iterable[tuple[str, str, str]] = (),
    ) -> "StatuteRegistry":
        """Build registry from curated aliases, gii-toc.xml slugs, and loaded (slug, jurabk, amtabk)."""
        reg = cls()

        # 1. Seed curated aliases (uppercase key -> canonical jurabk)
        for alias, canonical in CURATED_ABBR_ALIASES.items():
            reg.abbr_to_canonical[alias.upper()] = canonical

        # 2. Add TOC slugs as known federal statutes (avoiding stop words & ultra-short noise)
        for entry in toc_entries:
            slug_key = entry.slug.upper()
            if len(slug_key) >= 2 and slug_key not in NON_STATUTE_TOKENS:
                reg.abbr_to_canonical.setdefault(slug_key, entry.slug.upper())
            # Also register underscore-free / space variant for slugs like ao_1977 -> AO 1977
            space_key = entry.slug.replace("_", " ").upper()
            if len(space_key) >= 2 and space_key not in NON_STATUTE_TOKENS:
                reg.abbr_to_canonical.setdefault(space_key, space_key)

        # 3. Register actually loaded statutes with authoritative jurabk & amtabk
        for slug, jurabk, amtabk in loaded_statutes:
            canon = jurabk.strip()
            if not canon:
                continue
            reg.loaded_canonicals.add(canon.upper())
            reg.abbr_to_canonical[canon.upper()] = canon
            reg.abbr_to_canonical[slug.strip().upper()] = canon
            if amtabk and amtabk.strip():
                reg.abbr_to_canonical[amtabk.strip().upper()] = canon
            # If jurabk has a year suffix like "AO 1977" or "OWiG 1968", also map base prefix if not conflicting
            m = re.match(r"^([A-Za-zÄÖÜäöüß]+)\s+(?:19|20)\d{2}$", canon)
            if m:
                base = m.group(1).upper()
                if base not in NON_STATUTE_TOKENS:
                    reg.abbr_to_canonical.setdefault(base, canon)

        return reg

    def resolve_abbr(self, token: str) -> str | None:
        key = re.sub(r"\s+", " ", token.strip()).upper()
        if not key or key in NON_STATUTE_TOKENS:
            return None
        return self.abbr_to_canonical.get(key)

    def resolve_genitive_prefix(self, text: str) -> tuple[str, int] | None:
        """If `text` starts with a known genitive statute title, return (canonical_jurabk, match_end)."""
        for pat, canon in GENITIVE_TITLE_PATTERNS:
            m = pat.match(text)
            if m:
                # Re-map through abbr_to_canonical in case a loaded statute provides authoritative jurabk
                resolved = self.abbr_to_canonical.get(canon.upper(), canon)
                return (resolved, m.end())
        return None

    def is_loaded(self, canonical_jurabk: str) -> bool:
        return canonical_jurabk.upper() in self.loaded_canonicals

    def save(self, path: Path) -> None:
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(
            json.dumps(
                {
                    "loaded_canonicals": sorted(self.loaded_canonicals),
                    "abbr_count": len(self.abbr_to_canonical),
                },
                ensure_ascii=False,
                indent=2,
            ),
            encoding="utf-8",
        )
