"""Unit tests for German statutory cross-reference (Verweisungen) extraction."""

from pipeline.citations import extract_citations
from pipeline.registry import StatuteRegistry


def _make_registry() -> StatuteRegistry:
    return StatuteRegistry.build(
        loaded_statutes=[
            ("gg", "GG", "GG"),
            ("bgb", "BGB", "BGB"),
            ("stgb", "StGB", "StGB"),
            ("vwvfg", "VwVfG", "VwVfG"),
            ("sgb_10", "SGB 10", "SGB X"),
        ]
    )


def test_internal_single_with_absatz_and_satz():
    reg = _make_registry()
    refs = extract_citations(
        "Der Schadensersatz richtet sich nach § 280 Abs. 1 Satz 2.",
        current_jurabk="BGB",
        statute_kinds={"paragraph"},
        registry=reg,
    )
    assert len(refs) == 1
    r = refs[0]
    assert r.scope == "internal"
    assert r.target_statute == "BGB"
    assert r.target_kind == "paragraph"
    assert r.target_label == "280"
    assert r.absatz == 1
    assert r.satz == 2


def test_external_abbreviation_and_genitive_title():
    reg = _make_registry()
    text = (
        "Es gelten § 433 BGB sowie § 35 Abs. 1 des Verwaltungsverfahrensgesetzes "
        "und Art. 20 Abs. 3 GG."
    )
    refs = extract_citations(
        text,
        current_jurabk="StGB",
        statute_kinds={"paragraph"},
        registry=reg,
    )
    assert [(r.scope, r.target_statute, r.target_kind, r.target_label, r.absatz) for r in refs] == [
        ("external", "BGB", "paragraph", "433", None),
        ("external", "VwVfG", "paragraph", "35", 1),
        ("external", "GG", "article", "20", 3),
    ]


def test_plural_list_propagates_external_statute():
    reg = _make_registry()
    refs = extract_citations(
        "Die §§ 280, 281 und 286 BGB sind entsprechend anzuwenden.",
        current_jurabk="VwVfG",
        statute_kinds={"paragraph"},
        registry=reg,
    )
    assert len(refs) == 3
    assert all(r.scope == "external" and r.target_statute == "BGB" for r in refs)
    assert [r.target_label for r in refs] == ["280", "281", "286"]


def test_range_citation_and_dynamic_modality():
    reg = _make_registry()
    refs = extract_citations(
        "Für die Fristberechnung gelten die §§ 186 bis 193 BGB in der jeweils geltenden Fassung.",
        current_jurabk="VwVfG",
        statute_kinds={"paragraph"},
        registry=reg,
    )
    assert len(refs) == 1
    r = refs[0]
    assert r.scope == "external"
    assert r.target_statute == "BGB"
    assert r.target_label == "186"
    assert r.range_end_label == "193"
    assert r.modality == "dynamic"


def test_eu_regulation_and_amending_act_are_not_internal_false_positives():
    reg = _make_registry()
    text = (
        "Gemäß Artikel 6 Abs. 1 der Verordnung (EU) 2016/679 sowie "
        "Artikel 2 des Gesetzes vom 12. Mai 2020 gilt Folgendes."
    )
    refs = extract_citations(
        text,
        current_jurabk="BGB",
        statute_kinds={"paragraph"},
        registry=reg,
    )
    assert refs == []


def test_sgb_roman_numeral_and_genitive():
    reg = _make_registry()
    refs = extract_citations(
        "Nach § 31 SGB X sowie § 45 des Zehnten Buches Sozialgesetzbuch.",
        current_jurabk="VwVfG",
        statute_kinds={"paragraph"},
        registry=reg,
    )
    assert [(r.scope, r.target_statute, r.target_label) for r in refs] == [
        ("external", "SGB 10", "31"),
        ("external", "SGB 10", "45"),
    ]


def test_real_world_chained_and_subdivision_citations():
    reg = StatuteRegistry.build(
        loaded_statutes=[
            ("bgb", "BGB", "BGB"),
            ("hgb", "HGB", "HGB"),
            ("zpo", "ZPO", "ZPO"),
            ("aktg", "AktG", "AktG"),
            ("ao_1977", "AO 1977", "AO"),
        ]
    )
    # AktG § 100 style: Satz without Abs. before external statute
    refs1 = extract_citations(
        "Unternehmen von öffentlichem Interesse nach § 316a Satz 2 des Handelsgesetzbuchs sind.",
        current_jurabk="AktG",
        statute_kinds={"paragraph"},
        registry=reg,
    )
    assert [(r.scope, r.target_statute, r.target_label) for r in refs1] == [
        ("external", "HGB", "316a"),
    ]

    # AktG § 400 style: Nr. 1 oder 1a before external statute
    refs2 = extract_citations(
        "wenn die Tat nicht in § 331 Nr. 1 oder 1a des Handelsgesetzbuchs mit Strafe bedroht ist.",
        current_jurabk="AktG",
        statute_kinds={"paragraph"},
        registry=reg,
    )
    assert [(r.scope, r.target_statute, r.target_label) for r in refs2] == [
        ("external", "HGB", "331"),
    ]

    # AO § 265 style: mixed comma-list + trailing range + backward propagation across ", § 1961"
    refs3 = extract_citations(
        "die Vorschriften der §§ 1958, 1960 Absatz 3, § 1961 des Bürgerlichen Gesetzbuchs "
        "sowie der §§ 747, 748, 778, 779, 781 bis 784 der Zivilprozessordnung",
        current_jurabk="AO 1977",
        statute_kinds={"paragraph"},
        registry=reg,
    )
    assert [(r.scope, r.target_statute, r.target_label, r.range_end_label) for r in refs3] == [
        ("external", "BGB", "1958", None),
        ("external", "BGB", "1960", None),
        ("external", "BGB", "1961", None),
        ("external", "ZPO", "747", None),
        ("external", "ZPO", "748", None),
        ("external", "ZPO", "778", None),
        ("external", "ZPO", "779", None),
        ("external", "ZPO", "781", "784"),
    ]

    # AktG § 54 style: coordinated "§ 53 ... oder § 53b Abs. 1 Satz 1 oder Abs. 7 des Gesetzes über das Kreditwesen"
    refs4 = extract_citations(
        "nach § 53 Abs. 1 Satz 1 oder § 53b Abs. 1 Satz 1 oder Abs. 7 des Gesetzes über das Kreditwesen",
        current_jurabk="AktG",
        statute_kinds={"paragraph"},
        registry=reg,
    )
    assert [(r.scope, r.target_statute, r.target_label) for r in refs4] == [
        ("externalKnownUnloaded", "KredWG", "53"),
        ("externalKnownUnloaded", "KredWG", "53b"),
    ]

    # BGB -> EGBGB compound "Artikel 246a § 1 Absatz 1 des Einführungsgesetzes zum Bürgerlichen Gesetzbuche"
    reg_eg = StatuteRegistry.build(
        loaded_statutes=[("bgb", "BGB", "BGB"), ("bgbeg", "BGBEG", "EGBGB")]
    )
    refs5 = extract_citations(
        "nach Artikel 246a § 1 Absatz 1 Nummer 16 des Einführungsgesetzes zum Bürgerlichen Gesetzbuche",
        current_jurabk="BGB",
        statute_kinds={"paragraph"},
        registry=reg_eg,
    )
    assert [(r.scope, r.target_statute, r.target_label, r.absatz) for r in refs5] == [
        ("external", "BGBEG", "Art 246a § 1", 1),
    ]

    # "§ 218 und Absatz 4 Satz 2" must NOT attach Absatz 4 to § 218
    refs6 = extract_citations(
        "Es gelten § 218 und Absatz 4 Satz 2 entsprechend.",
        current_jurabk="BGB",
        statute_kinds={"paragraph"},
        registry=reg_eg,
    )
    assert [(r.target_label, r.absatz) for r in refs6] == [("218", None)]


def test_stpo_catalog_headings_comma_subdivs_and_sgb_short_books():
    reg = StatuteRegistry.build(
        loaded_statutes=[
            ("stpo", "StPO", "StPO"),
            ("stgb", "StGB", "StGB"),
            ("ao_1977", "AO 1977", "AO"),
            ("sgb_5", "SGB 5", "SGB V"),
            ("sgb_11", "SGB 11", "SGB XI"),
        ]
    )
    # StPO § 81a style: comma between subdivisions ("Absatz 1 Nummer 1, Absatz 2 und 3")
    refs1 = extract_citations(
        "Straftat nach § 315a Absatz 1 Nummer 1, Absatz 2 und 3, "
        "§ 315c Absatz 1 Nummer 1 Buchstabe a, Absatz 2 und 3 oder § 316 des Strafgesetzbuchs",
        current_jurabk="StPO",
        statute_kinds={"paragraph"},
        registry=reg,
    )
    assert [(r.scope, r.target_statute, r.target_label) for r in refs1] == [
        ("external", "StGB", "315a"),
        ("external", "StGB", "315c"),
        ("external", "StGB", "316"),
    ]

    # StPO § 100a style: catalog headings ("1. aus dem Strafgesetzbuch: ... 2. aus der Abgabenordnung: ...")
    refs2 = extract_citations(
        "(2) Schwere Straftaten sind: 1. aus dem Strafgesetzbuch: a) Bestechung nach § 108e, "
        "b) Landesverrat nach §§ 109d bis 109h, 2. aus der Abgabenordnung: Steuerhinterziehung nach § 370.",
        current_jurabk="StPO",
        statute_kinds={"paragraph"},
        registry=reg,
    )
    assert [(r.scope, r.target_statute, r.target_label, r.range_end_label) for r in refs2] == [
        ("external", "StGB", "108e", None),
        ("external", "StGB", "109d", "109h"),
        ("external", "AO 1977", "370", None),
    ]

    # SGB 11 § 5 style: short-form cross-book reference ("des Fünften Buches" -> SGB 5)
    refs3 = extract_citations(
        "nach den §§ 20d bis 20f des Fünften Buches",
        current_jurabk="SGB 11",
        statute_kinds={"paragraph"},
        registry=reg,
    )
    assert [(r.scope, r.target_statute, r.target_label, r.range_end_label) for r in refs3] == [
        ("external", "SGB 5", "20d", "20f"),
    ]
