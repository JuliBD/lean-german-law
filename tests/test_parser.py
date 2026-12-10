"""Unit tests for gii-norm.dtd XML parsing, hierarchy, repealed ranges, and amendments."""

import xml.etree.ElementTree as ET

from pipeline.parser import classify_enbez, detect_sanction_kind, expand_repealed_range, parse_statute_xml
from pipeline.registry import StatuteRegistry


def test_expand_repealed_range_numeric_and_alphanumeric():
    assert expand_repealed_range("(XXXX) §§ 3 bis 6") == [
        {"kind": "paragraph", "label": "3"},
        {"kind": "paragraph", "label": "4"},
        {"kind": "paragraph", "label": "5"},
        {"kind": "paragraph", "label": "6"},
    ]
    assert expand_repealed_range("(XXXX) §§ 109b und 109c") == [
        {"kind": "paragraph", "label": "109b"},
        {"kind": "paragraph", "label": "109c"},
    ]


def test_classify_enbez_variants():
    assert classify_enbez("§ 312g")[:2] == ("paragraph", "312g")
    assert classify_enbez("Art 20a")[:2] == ("article", "20a")
    assert classify_enbez("Inhaltsübersicht")[:2] == ("toc", "Inhaltsübersicht")
    assert classify_enbez("Präambel")[:2] == ("preamble", "Präambel")
    assert classify_enbez("Anlage 1")[:2] == ("annex", "1")


def test_parse_minimal_gii_xml():
    xml_text = """
    <dokumente builddate="20261201120000" doknr="BJNR999990001">
      <norm doknr="BJNR999990001">
        <metadaten>
          <jurabk>TestG</jurabk>
          <amtabk>TestG</amtabk>
          <ausfertigung-datum>2020-05-01</ausfertigung-datum>
          <fundstelle><periodikum>BGBl</periodikum><zitstelle>I 2020, 100</zitstelle></fundstelle>
          <langue>Testgesetz</langue>
          <standangabe>
            <standtyp>Sonst</standtyp>
            <standkommentar>Änderung durch Art. 1 G v. 2.3.2024 I Nr. 10 ist nicht ausführbar</standkommentar>
          </standangabe>
        </metadaten>
      </norm>
      <norm doknr="BJNR999990001BJNG0001">
        <metadaten>
          <jurabk>TestG</jurabk>
          <gliederungseinheit>
            <gliederungskennzahl>010</gliederungskennzahl>
            <gliederungsbez>Abschnitt 1</gliederungsbez>
            <gliederungstitel>Allgemeines</gliederungstitel>
          </gliederungseinheit>
        </metadaten>
      </norm>
      <norm doknr="BJNR999990001BJNE0001">
        <metadaten>
          <jurabk>TestG</jurabk>
          <enbez>§ 1</enbez>
          <titel>Grundsatz</titel>
        </metadaten>
        <textdaten>
          <text format="XML">
            <Content>
              <P>(1) Es gilt § 3.</P>
              <P>(2) Näheres regelt eine Verordnung.</P>
            </Content>
          </text>
        </textdaten>
      </norm>
      <norm doknr="BJNR999990001BJNE0002">
        <metadaten>
          <jurabk>TestG</jurabk>
          <enbez>(XXXX) §§ 2 bis 4</enbez>
          <titel>(weggefallen)</titel>
        </metadaten>
      </norm>
    </dokumente>
    """
    root = ET.fromstring(xml_text)
    reg = StatuteRegistry.build(loaded_statutes=[("testg", "TestG", "TestG")])
    parsed = parse_statute_xml("testg", root, reg)

    assert parsed["jurabk"] == "TestG"
    assert parsed["ausfertigungDatum"] == {"year": 2020, "month": 5, "day": 1}
    assert parsed["standangaben"][0]["isUnexecutable"] is True
    assert parsed["standangaben"][0]["date"] == {"year": 2024, "month": 3, "day": 2}
    assert len(parsed["hierarchy"]) == 1
    assert len(parsed["norms"]) == 2
    assert parsed["norms"][0]["absatzCount"] == 2
    assert parsed["norms"][0]["maxAbsatz"] == 2
    assert parsed["norms"][0]["gliederungKennzahl"] == "010"
    assert parsed["norms"][0]["refs"][0]["targetKey"] == {"kind": "paragraph", "label": "3"}
    assert parsed["norms"][1]["status"] == "repealed"
    assert len(parsed["norms"][1]["repealedMembers"]) == 3


def test_detect_sanction_kind():
    assert detect_sanction_kind(
        "Bußgeldvorschriften",
        "(1) Ordnungswidrig handelt, wer vorsätzlich oder fahrlässig entgegen § 5 Abs. 1 ...",
    ) == "administrativeFine"
    assert detect_sanction_kind(
        "Strafvorschriften",
        "Mit Freiheitsstrafe bis zu drei Jahren oder mit Geldstrafe wird bestraft, wer entgegen § 12 ...",
    ) == "criminal"
    assert detect_sanction_kind(
        "Begriffsbestimmungen",
        "(1) Im Sinne dieses Gesetzes ist eine Anlage ...",
    ) == "none"
