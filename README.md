# `lean-german-law` — Formale Strukturprüfung des deutschen Bundesrechts in Lean 4

> **[English version → README.en.md](README.en.md)** | **[Detailliertes Fehler-Dossier (DE) → reports/bestaetigte_fehler.md](reports/bestaetigte_fehler.md)** | **[Confirmed Bugs Dossier (EN) → reports/confirmed_bugs.md](reports/confirmed_bugs.md)**
>
> *Transparenzhinweis: Dieses Projekt (Architektur, Python-Pipeline, Lean-4-Ontologie, Verifier, Beweise und Audit-Auswertung) wurde mit **Gemini 4 Neon** erstellt. Die eigentliche Prüfung des Bundesrechts erfolgt vollständig deterministisch durch XML-Parsing und den Lean-4-Compiler. Die hier aufgeführten bestätigten Funde wurden von **Gemini 4 Neon** direkt gegen die amtlichen Texte auf `gesetze-im-internet.de` und im Bundesgesetzblatt (`recht.bund.de`) verifiziert; vom Repo-Autor selbst wurden nur wenige Top-Beispiele stichprobenartig im Browser gegengecheckt (keine Prüfung durch menschliche Juristen).*

Eine **Lean-4-Formalisierung und automatisierte Strukturprüfung** des gesamten konsolidierten deutschen Bundesrechts auf Basis der amtlichen XML-Daten von [`gesetze-im-internet.de`](https://www.gesetze-im-internet.de/) (`gii-toc.xml` + `gii-norm.dtd`).

In einem vollständigen Durchlauf über alle **6.153 Bundesgesetze und Rechtsverordnungen** (**109.732 Normen**, **15.564 Gliederungseinheiten**, **219.990 extrahierte Verweisungen**) prüft der native Lean-4-Verifier (`german-law-lint`) den gesamten Bundesrechtsbestand in **37 Sekunden** — und hat dabei unter anderem **aktuelle Redaktionsversehen und fehlende Folgeänderungen in erst 2026 verkündeten Bundesgesetzen** aufgedeckt, die sowohl auf `gesetze-im-internet.de` als auch im amtlichen **Bundesgesetzblatt (`recht.bund.de`)** nachweisbar sind.

---

## Highlight: Bestätigte Fehler im geltenden Bundesrecht (Stand: Dezember 2026)

Alle nachfolgenden Fehler wurden von **Gemini 4 Neon** direkt gegen den amtlichen Volltext auf `gesetze-im-internet.de` sowie die verkündeten **Bundesgesetzblatt-PDFs (`recht.bund.de`)** gegengeprüft (mit wenigen manuellen Stichproben des Repo-Autors im Browser) und in [`GermanLaw/ConfirmedFaults.lean`](GermanLaw/ConfirmedFaults.lean) als **maschinenprüfbare Lean-4-Theoreme** (`native_decide`, 0 `sorry`) hinterlegt.

### Übersicht nach potenzieller praktischer Auswirkung (Impact-Ranking)

| Stufe | Rang | Norm / Verweis | Rechtliche & praktische Auswirkung |
| :---: | ---: | --- | --- |
| 🔴 **Hoch** | 1 | [`EnWG § 95 Abs. 1 Nr. 4c`](https://www.gesetze-im-internet.de/enwg_2005/__95.html) → [`§ 35h Abs. 7`](https://www.gesetze-im-internet.de/enwg_2005/__35h.html) *(Pflicht steht in [`§ 35j Abs. 7`](https://www.gesetze-im-internet.de/enwg_2005/__35j.html))* | **Echte Bußgeldlücke (Art. 103 Abs. 2 GG):** Genehmigungspflicht bei Umstellung/Reduzierung von L-Gas-Speichern gilt fort, Bußgeldvorschrift verweist aber ins Leere |
| 🔴 **Hoch** | 2 | [`AO § 31b Abs. 3a`](https://www.gesetze-im-internet.de/ao_1977/__31b.html) → [`GwG § 50c`](https://www.gesetze-im-internet.de/gwg_2017/index.html) *(existiert nicht im GwG)* | **Unanwendbare Norm in der Abgabenordnung:** Datenübermittlungspflicht an eine nicht existierende Landesstelle läuft wegen `§ 30 AO` (Steuergeheimnis) rechtlich ins Leere |
| 🔴 **Hoch** | 3 | [`TierSchNutztV § 44 Nr. 44b`](https://www.gesetze-im-internet.de/tierschnutztv/__44.html) → [`§ 35 Abs. 7`](https://www.gesetze-im-internet.de/tierschnutztv/__35.html) *(Pflicht steht in [`§ 35a Abs. 7`](https://www.gesetze-im-internet.de/tierschnutztv/__35a.html))* | **Nicht durchsetzbare Tierschutz-Bußgeldnorm** (Art. 103 Abs. 2 GG) |
| 🔴 **Hoch** | 4 | [`BMG § 54 Abs. 2 Nr. 5`](https://www.gesetze-im-internet.de/bmg/__54.html) → [`§ 28 Abs. 4`](https://www.gesetze-im-internet.de/bmg/__28.html) *(Pflicht steht in [`§ 28 Abs. 3`](https://www.gesetze-im-internet.de/bmg/__28.html))* | **Nicht durchsetzbare Bußgeldnorm** (bis 1.000 €, Art. 103 Abs. 2 GG) bei Auskunftsanordnungen ggü. Binnenschiffseignern |
| 🟠 **Mittel** | 5 | [`FStrG § 17b Abs. 7`](https://www.gesetze-im-internet.de/fstrg/__17b.html) / [`§ 17e`](https://www.gesetze-im-internet.de/fstrg/__17e.html) → [`VwVfG § 74 Abs. 7`](https://www.gesetze-im-internet.de/vwvfg/__74.html) *(neu: [`§ 74b`](https://www.gesetze-im-internet.de/vwvfg/__74b.html))* & [`BBergG § 57e`](https://www.gesetze-im-internet.de/bbergg/__57e.html) / [`EnWG § 43a`](https://www.gesetze-im-internet.de/enwg_2005/__43a.html) / [`LuftVG § 10`](https://www.gesetze-im-internet.de/luftvg/__10.html) → [`VwVfG § 73 Abs. 6, 8, 9`](https://www.gesetze-im-internet.de/vwvfg/__73.html) | **Verfahrensrechtliche Unschärfe in der Planfeststellung** (Autobahnen, Stromnetze, Wasserstoffspeicher, Flughäfen) nach der Juli-2026-Reform (`BGBl. 2026 I Nr. 224`) |
| 🟠 **Mittel** | 6 | [`BBergG § 120a Abs. 2`](https://www.gesetze-im-internet.de/bbergg/__120a.html) & [`WHG § 99b Abs. 2`](https://www.gesetze-im-internet.de/whg_2009/__99b.html) → [`BImSchG § 65 Abs. 3`](https://www.gesetze-im-internet.de/bimschg/__65.html) *(nur Abs. 1–2)* | **Doppeltes Off-by-One-Redaktionsversehen im selben Oktober-2026-Gesetz** (`BGBl. 2026 I Nr. 304`); Verjährungsregeln für Gesundheitsschäden, auslegungsbedürftig |
| 🟠 **Mittel** | 7 | [`BBhV § 38f`](https://www.gesetze-im-internet.de/bbhv/__38f.html) & [`§ 39b`](https://www.gesetze-im-internet.de/bbhv/__39b.html) → [`SGB XI § 38a`](https://www.gesetze-im-internet.de/sgb_11/index.html) *(verschoben in [`§§ 45f–45h`](https://www.gesetze-im-internet.de/sgb_11/__45f.html))* | Aktive Bundesbeihilfe-Regelung für Pflege-Wohngruppen verweist auf aufgehobene SGB-XI-Norm |
| 🟠 **Mittel** | 8 | [`ALG § 36 Abs. 1`](https://www.gesetze-im-internet.de/alg/__36.html) & [`AufAG § 1 Abs. 1`](https://www.gesetze-im-internet.de/aufag/__1.html) → [`SGB V § 44c`](https://www.gesetze-im-internet.de/sgb_5/index.html) *(erst ab 1.1.2028)* | 17-monatige Inkrafttretens-Desynchronisation bei der neuen Teilarbeitsunfähigkeit |
| 🟠 **Mittel** | 9 | [`ÜSchuldStatG § 5 Abs. 2 Nr. 3`](https://www.gesetze-im-internet.de/_schuldstatg/__5.html) → [`SGB XII § 11 Abs. 5 Satz 2`](https://www.gesetze-im-internet.de/sgb_12/__11.html) *(gemeint: `Abs. 4 Satz 2`)* | Off-by-One-Rechtsgrundlage für amtliche Überschuldungsstatistik |
| 🟡 **Gering** | 10–14 | `EnSiG § 30`, `BAFinBefugV § 1`, `BeitrVV § 2`, `KSpG § 43`, `PAngV § 20`, `WpHG § 120`, `BörsG § 50`, `BLG § 34`, `AVBFernwärmeV § 34`, `AO § 180` + 28 *nicht ausführbare* Änderungen | Tote Bußgeldtatbestände (Grundpflicht ebenfalls entfallen), tote Krisenauslöser/Ermächtigungen & langjährige Altlasten (Details in [`reports/bestaetigte_fehler.md`](reports/bestaetigte_fehler.md)) |

### 1. Verweis auf nicht existierenden `§ 65 Absatz 3 BImSchG` (Oktober 2026, `BGBl. 2026 I Nr. 304`)
Im **Gesetz zur Umsetzung der Industrieemissions-Richtlinie (EU) 2024/1785** vom 13. Oktober 2026 ([BGBl. 2026 I Nr. 304](https://www.recht.bund.de/bgbl/1/2026/304/VO.html), [amtliche PDF](https://www.recht.bund.de/bgbl/1/2026/304/regelungstext.pdf?__blob=publicationFile&v=1)) wurden im selben Artikelgesetz drei Normen neu gefasst bzw. eingefügt:
- **Art. 1 Nr. 42 (S. 16):** [`§ 65 BImSchG`](https://www.gesetze-im-internet.de/bimschg/__65.html) (*Schadensersatz*) hat **nur zwei Absätze**: **(1)** Haftung und **(2)** dreijährige Verjährung. Einen **Absatz 3** gibt es nicht.
- **Art. 4 Nr. 10 (S. 40):** [`§ 120a Abs. 2 BBergG`](https://www.gesetze-im-internet.de/bbergg/__120a.html) verweist wörtlich auf *„**§ 65 Absatz 3** des Bundes-Immissionsschutzgesetzes“*.
- **Art. 2 Nr. 11 (S. 26) — Zwillingsfehler:** [`§ 99b Abs. 2 WHG`](https://www.gesetze-im-internet.de/whg_2009/__99b.html) verweist ebenfalls wörtlich: *„Für die Verjährung von Schadensersatzansprüchen nach Absatz 1 ist **§ 65 Absatz 3** des Bundes-Immissionsschutzgesetzes entsprechend anzuwenden.“*

![Gegenüberstellung: § 65 BImSchG (nur Absätze 1 und 2) vs. § 120a Abs. 2 BBergG (verweist auf § 65 Absatz 3 BImSchG)](docs/images/bug_bbergg_120a_vs_bimschg_65.jpg)

- **Lean-4-Beweise:** `bug_bbergg_120a_cites_nonexistent_bimschg_65_abs3`, `bug_whg_99b_cites_nonexistent_bimschg_65_abs3`

---

### 2. Halb aktualisierter Paragraph nach der `VwVfG`-Reform vom Juli 2026 (`FStrG § 17b Abs. 7` → `VwVfG § 74 Abs. 7`)
Durch das **Infrastruktur-Zukunftsgesetz** vom 22. Juli 2026 ([BGBl. 2026 I Nr. 224](https://www.recht.bund.de/bgbl/1/2026/224/VO.html), [amtliche PDF](https://www.recht.bund.de/bgbl/1/2026/224/regelungstext.pdf?__blob=publicationFile&v=1)) wurde [`§ 74 VwVfG`](https://www.gesetze-im-internet.de/vwvfg/__74.html) von 7 auf **6 Absätze** verkürzt; der frühere Abs. 7 (*Entfallen von Planfeststellung und Plangenehmigung*) wurde in den neuen [`§ 74b VwVfG`](https://www.gesetze-im-internet.de/vwvfg/__74b.html) ausgelagert.
- In [`§ 17b FStrG`](https://www.gesetze-im-internet.de/fstrg/__17b.html) (geändert durch Art. 4 Nr. 15, S. 13 der PDF) wurde **Absatz (4)** korrekt auf **`§ 74b VwVfG`** umgestellt.
- **Drei Absätze weiter in demselben Paragraphen** wurde **Absatz (7)** übersehen und verweist weiterhin auf den nicht mehr existierenden **`§ 74 Absatz 7 VwVfG`** (ebenso [`§ 17e FStrG`](https://www.gesetze-im-internet.de/fstrg/__17e.html)).

![Gegenüberstellung: § 74 VwVfG (endet bei Abs. 6) vs. § 17b FStrG (Abs. 4 nennt § 74b VwVfG, Abs. 7 nennt noch § 74 Absatz 7 VwVfG)](docs/images/bug_fstrg_17b_vs_vwvfg_74.jpg)

- **Lean-4-Beweis:** `bug_fstrg_17b_cites_nonexistent_vwvfg_74_abs7`

---

### Weitere bestätigte Funde (Auswahl — alle Details in [`reports/bestaetigte_fehler.md`](reports/bestaetigte_fehler.md))

| # | Quellnorm | Zielnorm (Problem) | Kurzbeschreibung | Lean-4-Theorem |
| --- | --- | --- | --- | --- |
| 3 | `BBergG § 57e Abs. 8`, `EnWG § 43a`/`§ 43d`, `LuftVG § 10`, `MBPlG § 2` | `VwVfG § 73 Abs. 6, 8, 9` (**existieren nicht mehr**) | `§ 73 VwVfG` wurde im Juli 2026 auf Abs. (1)–(4) verkürzt (Erörterungstermin → `§ 73b`); mehrere Infrastrukturgesetze verweisen noch auf Abs. 6/8/9 | `bug_bbergg_57e_cites_nonexistent_vwvfg_73_abs6`, `bug_enwg_43a_cites_nonexistent_vwvfg_73_abs6_and_9` |
| 4 | `AO § 31b Abs. 3a` | `GwG § 50c` (**existiert nicht**) | Die Abgabenordnung verpflichtet Finanzbehörden zur Datenübermittlung an eine Stelle nach `§ 50c GwG` — `§ 50c GwG` existiert nicht (vgl. amtlicher Vermerk im GwG: *„nicht ausführbar, da § 50c nicht vorhanden ist“*) | `bug_ao_31b_cites_nonexistent_gwg_50c`, `bug_gwg_2017_has_unexecutable_amendment` |
| 5 | `BBhV § 38f`, `§ 39b` | `SGB XI § 38a` (**aufgehoben / verschoben**) | Bundesbeihilfeverordnung verweist auf `§ 38a SGB XI` (Wohngruppenzuschlag), der aufgehoben und in `§§ 45f–45h SGB XI` überführt wurde | `bug_bbhv_38f_cites_missing_sgb11_38a` |
| 6 | `ALG § 36 Abs. 1`, `AufAG § 1 Abs. 1` | `SGB V § 44c` (**erst ab 1.1.2028 in Kraft**) | Inkrafttretens-Desynchronisation: Beide Normen verweisen bereits 2026 auf `§ 44c SGB V` (*Teilarbeitsunfähigkeit*), der erst zum 1.1.2028 in Kraft tritt | *(im Voll-Audit `reports/structural_audit.json` dokumentiert)* |
| 7 | `EnSiG § 30 Abs. 2` | `EnWG §§ 50a–50d` (**weggefallen**) | Energiesicherungsgesetz definiert drohende Energieknappheit über weggefallene Kraftwerksabruf-Normen | `bug_ensig_30_cites_repealed_enwg_50a` |
| 8 | `BAFinBefugV § 1 Nr. 1`, `BeitrVV § 2 Abs. 3` | `WpHG § 102`, `SGB IV § 134` (**weggefallen**) | Geltende Verordnungsermächtigung (BaFin) bzw. Beitragsberechnungsformel verweisen auf weggefallene Vorschriften | `bug_bafinbefugv_1_cites_repealed_wphg_102`, `bug_beitrvv_2_cites_repealed_sgb4_134` |
| 9 | `ÜSchuldStatG § 5 Abs. 2 Nr. 3` | `SGB XII § 11 Abs. 5 Satz 2` (**existiert nicht**) | `§ 11 SGB XII` hat nur 4 Absätze; Schuldnerberatung steht in **Abs. 4 Satz 2** | `bug_ueschuldstatg_5_cites_nonexistent_sgb12_11_abs5` |
| 10 | `AO § 180 Abs. 1 Nr. 3`, `AVBFernwärmeV § 34`, `BLG § 34` | `BewG § 118`, `HGB § 4`, `BGB § 225` (**weggefallen**) | Langjährige Alt-Verweise (u. a. `§ 4 HGB`, aufgehoben 1998; `§ 225 BGB` + Bedeutungswechsel `§ 209 BGB` seit 2002) | `bug_ao_180_cites_repealed_bewg_118`, `bug_avbfernwaermev_34_cites_repealed_hgb_4`, `bug_blg_34_cites_repealed_bgb_225` |

### Defekte Straf- & Bußgeldvorschriften (`brokenSanctionRef`, Art. 103 Abs. 2 GG)

Der Lean-4-Verifier klassifiziert jede Norm automatisch nach `SanctionKind` (`Strafvorschrift` / `Bußgeldvorschrift`) und hebt Verweise auf fehlende Absätze oder weggefallene Bezugsnormen als eigene Hochprioritäts-Fehlerklasse **`brokenSanctionRef`** hervor (verfassungsrechtlich relevant wegen des Bestimmtheitsgebots aus Art. 103 Abs. 2 GG). Bestätigte Treffer (alle als Lean-4-Theoreme bewiesen):

| Bußgeldvorschrift | Defekte Bezugsnorm | Sachverhalt | Lean-4-Theorem |
| --- | --- | --- | --- |
| [`PAngV 2022 § 20 Nr. 1`](https://www.gesetze-im-internet.de/pangv_2022/__20.html) | [`PAngV § 18`](https://www.gesetze-im-internet.de/pangv_2022/__18.html) (**weggefallen**, Okt. 2026) | Preisangabenverordnung bebußt weiterhin Verstöße *„entgegen § 18“*, obwohl `§ 18` am 19.10.2026 (`BGBl. 2026 I Nr. 314`) aufgehoben wurde | `sanction_pangv_20_cites_repealed_18` |
| [`KSpG § 43 Abs. 1 Nr. 16d`](https://www.gesetze-im-internet.de/kspg/__43.html) | [`KSpG § 33 Abs. 5 Satz 1`](https://www.gesetze-im-internet.de/kspg/__33.html) (**existiert nicht**) | Kohlendioxid-Speicherungsgesetz bebußt Verstöße gegen `§ 33 Abs. 5 Satz 1`; `§ 33 KSpG` hat nur die Absätze **(1)–(4)** | `sanction_kspg_43_cites_nonexistent_33_abs5` |
| [`WpHG § 120 Abs. 8 Nr. 122`](https://www.gesetze-im-internet.de/wphg/__120.html) | [`WpHG § 82 Abs. 11`](https://www.gesetze-im-internet.de/wphg/__82.html) (**existiert nicht**) | Wertpapierhandelsgesetz bebußt Verstöße gegen `§ 82 Abs. 11`; `§ 82 WpHG` endet bei **(9)** | `sanction_wphg_120_cites_nonexistent_82_abs11` |
| [`BMG § 54 Abs. 2 Nr. 5`](https://www.gesetze-im-internet.de/bmg/__54.html) | [`BMG § 28 Abs. 4`](https://www.gesetze-im-internet.de/bmg/__28.html) (**existiert nicht**) | Bundesmeldegesetz bebußt Zuwiderhandlungen gegen Anordnungen nach `§ 28 Abs. 4`; `§ 28 BMG` hat nur die Absätze **(1)–(3)** | `sanction_bmg_54_cites_nonexistent_28_abs4` |
| [`EnWG § 95 Abs. 1 Nr. 4c & 5d`](https://www.gesetze-im-internet.de/enwg_2005/__95.html) | [`EnWG § 35h Abs. 7`](https://www.gesetze-im-internet.de/enwg_2005/__35h.html) *(Pflicht in [`§ 35j Abs. 7`](https://www.gesetze-im-internet.de/enwg_2005/__35j.html))* & [`§ 50f`](https://www.gesetze-im-internet.de/enwg_2005/__50f.html) (**weggefallen**) | `§ 35h EnWG` hat nur die Absätze **(1)–(3)**; `§ 50f EnWG` ist weggefallen | `sanction_enwg_95_cites_nonexistent_35h_abs7`, `sanction_enwg_95_cites_repealed_50f` |
| [`BörsG § 50 Abs. 1 Nr. 22`](https://www.gesetze-im-internet.de/b_rsg_2007/__50.html) | [`BörsG § 26e Satz 1`](https://www.gesetze-im-internet.de/b_rsg_2007/__26e.html) (**weggefallen**) | Börsengesetz bebußt fehlende Veröffentlichungen nach dem aufgehobenen `§ 26e BörsG` | `sanction_boersg_50_cites_repealed_26e` |

Außerdem wurden bundesweit **28 amtlich als *„nicht ausführbar“* vermerkte Gesetzesänderungen** (u. a. in `ApoG`, `GwG 2017`, `BKrFQG 2020`, `ZPO`, `StPO`, `VwGO`, `VwVfG`, `FamFG`), **67 offene dokumentarische Bearbeitungen** sowie **1 Metadaten-Datumsfehler** (`AMVerkRV`: Neufassung `1988-09-24` vor Ausfertigungsdatum `1988-11-24`) identifiziert.

---

## Selbst prüfen & Gegenkontrolle (Amtliche Quellen)

Bevor man ein Redaktionsversehen meldet oder zitiert, lässt sich jeder Befund in vier Schritten unabhängig prüfen:

1. **Konsolidierter Gesetzestext (`gesetze-im-internet.de`, BMJ / BfJ):**
   - Bug #1: [`§ 120a BBergG`](https://www.gesetze-im-internet.de/bbergg/__120a.html), [`§ 99b WHG`](https://www.gesetze-im-internet.de/whg_2009/__99b.html) vs. [`§ 65 BImSchG`](https://www.gesetze-im-internet.de/bimschg/__65.html)
   - Bug #2: [`§ 17b FStrG`](https://www.gesetze-im-internet.de/fstrg/__17b.html), [`§ 17e FStrG`](https://www.gesetze-im-internet.de/fstrg/__17e.html) vs. [`§ 74 VwVfG`](https://www.gesetze-im-internet.de/vwvfg/__74.html) & [`§ 74b VwVfG`](https://www.gesetze-im-internet.de/vwvfg/__74b.html)
   - Bug #3: [`§ 57e BBergG`](https://www.gesetze-im-internet.de/bbergg/__57e.html) vs. [`§ 73 VwVfG`](https://www.gesetze-im-internet.de/vwvfg/__73.html)
2. **Amtliches Verkündungsblatt & Berichtigungen (`recht.bund.de` — Bundesgesetzblatt):**
   - Direkte Verkündungs-PDFs: [BGBl. 2026 I Nr. 304](https://www.recht.bund.de/bgbl/1/2026/304/VO.html) (S. 16, 26, 40), [BGBl. 2026 I Nr. 224](https://www.recht.bund.de/bgbl/1/2026/224/VO.html) (S. 13), [BGBl. 2026 I Nr. 199](https://www.recht.bund.de/bgbl/1/2026/199/VO.html).
   - Prüfen, ob bereits eine amtliche **Berichtigung** erschienen ist: Auf [`recht.bund.de`](https://www.recht.bund.de/) in der *Bundesgesetzblatt-Recherche* nach `Berichtigung` suchen und die Filter `Bundesgesetzblatt → Teil I` sowie `Jahr der Verkündung → 2026` (bzw. `Typ`) setzen.
3. **Laufende Gesetzgebungsverfahren (`dip.bundestag.de`):**
   - Im Dokumentations- und Informationssystem des Bundestages ([`dip.bundestag.de`](https://dip.bundestag.de/)) in der 21. Wahlperiode nach `"120a" BBergG`, `"99b" WHG` oder `"17b" FStrG` suchen, um bereits eingebrachte Korrektur-Drucksachen (*Änderungsanträge*, *Rechtsbereinigungsgesetze*) auszuschließen.
4. **Bereits verkündete, künftig in Kraft tretende Fassungen (`buzer.de`):**
   - Auf [`buzer.de`](https://www.buzer.de/) prüfen, ob eine *künftige Fassung* bereits verkündet wurde und erst zu einem späteren Stichtag wirksam wird (wie bei `§ 44c SGB V` zum 1.1.2028).

### Wo meldet man bestätigte Redaktionsversehen?
- **Federführendes Fachministerium** des jeweiligen Gesetzes (schnellster Weg für eine Korrektur im nächsten Artikelgesetz):
  - `BBergG` / `BImSchG` / `WHG`: BMWE (Wirtschaft & Energie) bzw. BMUKN/BMUV (Umwelt)
  - `FStrG` / `VwVfG`: BMV (Verkehr) bzw. BMI (Inneres)
  - `AO` / `GwG`: BMF (Finanzen)
- **Bundesministerium der Justiz (BMJ)** (*Referat für Rechtsförmlichkeit / Rechtsbereinigung / Bundesgesetzblatt*): `poststelle@bmj.bund.de` (bzw. [bmj.de](https://www.bmj.de/)).
- Falls ein Fehler nur in der konsolidierten Darstellung auf `gesetze-im-internet.de` auftritt (nicht in der BGBl-PDF): **Bundesamt für Justiz (BfJ)** über das Feedback-Formular auf `gesetze-im-internet.de`.

---

## Ergebnisse des Voll-Audits (Alle 6.153 Bundesgesetze)

- **Geprüfte Gesetze & Verordnungen:** 6.153 / 6.153 (100 % des `gii-toc.xml`-Katalogs, 0 Parse-Fehler)
- **Komplett fehlerfreie Gesetze (0 Funde):** **4.309 / 6.153 (70,0 %)** — inklusive des **Grundgesetzes** (formal bewiesen in [`GermanLaw/Proofs.lean`](GermanLaw/Proofs.lean): `gg_has_valid_hierarchy`, `gg_has_unique_norms`, `gg_has_executable_amendments`)
- **Gesamtumfang:** 109.732 Normen (103.182 aktiv, 5.647 weggefallen) · 15.564 Gliederungsknoten · 219.990 Verweisungen (177.036 intern, 42.946 extern aufgelöst)
- **Vollständige Rohberichte:** [`reports/structural_audit.md`](reports/structural_audit.md) und [`reports/structural_audit.json`](reports/structural_audit.json)

### Ehrliche Einordnung (Signal vs. Rauschen)
Nicht alle 11.355 Roh-Funde in `structural_audit.json` sind echte Gesetzesfehler:
- **Hohes Signal (hunderte echte Befunde):** alle **28** `unexecutableAmendment`, **67** `pendingAmendmentDocumentation`, **1** `amendmentBeforeEnactment` sowie große Teile der gesetzesübergreifenden `absatzOutOfBounds` (126), `refToRepealedNorm` (430) und `danglingExternalRef` (382).
- **Absichtliche Übergangsvorschriften:** Altfallregelungen (z. B. `AGG § 33`, `EGBGB Art. 229`) verweisen teils bewusst auf historisches Recht für Altfälle.
- **Verbleibendes Parser-Rauschen:** Der Großteil der 8.552 `danglingInternalRef` entsteht, wenn ein Gesetz oder eine Gebührentabelle (`Anlage`) das Bezugsgesetz nur in der Überschrift oder im vorangehenden Satz nennt und in Folgezeilen unqualifiziert `§ 15` schreibt.

---

## Architektur & Projektstruktur

Das Projekt nutzt ein **duales Lean-4-Modell**:
1. **Kompilierte Lean-4-Gesetzesmodule (`GermanLaw/Statutes/*.lean`):** 42 zentrale Bundesgesetze (20 Kerngesetze wie `GG`, `BGB`, `StGB`, `ZPO`, `VwVfG`, `AO`, `EStG` + die Gesetze der bestätigten Struktur- und Sanktionsfehler) werden als typisierte Lean-4-Definitionen generiert (gechunkt für lineare Elaborationszeit) und erlauben direkte formale Beweise in [`GermanLaw/Proofs.lean`](GermanLaw/Proofs.lean) und [`GermanLaw/ConfirmedFaults.lean`](GermanLaw/ConfirmedFaults.lean) (**22 maschinengeprüfte Fehler-Theoreme**, 0 `sorry`).
2. **Vollkorpus-JSON-Modus (`german-law-lint --json-dir data/parsed`):** Derselbe Lean-4-Verifier prüft alle 6.153 geparsten Bundesgesetze in ~37 Sekunden ohne 6.000 `.olean`-Dateien kompilieren zu müssen.

```
GermanLaw/
├── Types.lean            # Rechtsontologie (Statute, Norm, HierarchyNode, CrossReference, Fault)
├── Json.lean             # Lean-4 FromJson / ToJson Codecs
├── Verify.lean           # Formaler Struktur-Verifier (14 Fehlerklassen inkl. brokenSanctionRef)
├── Proofs.lean           # Soundness-Beweise & Live-Theoreme zum Grundgesetz (GG)
├── ConfirmedFaults.lean  # 22 maschinengeprüfte Lean-4-Beweise realer Fehler im Bundesrecht
├── Statutes/             # Generierte Lean-4-Gesetzesmodule (42 Bundesgesetze)
├── Statutes.lean         # Generierter Sammel-Import
└── CorpusData.lean       # Generiertes compiledStatutes-Array
Main.lean                 # Natives CLI `german-law-lint`
pipeline/
├── fetch.py              # Download & Caching von gii-toc.xml + xml.zip
├── registry.py           # Abkürzungs- & Genitivtitel-Register des Bundesrechts
├── citations.py          # Parser für deutsche Verweisungen (Ketten, Bereiche, Kataloge, SGB-Kurzformen)
├── parser.py             # Deterministischer gii-norm.dtd XML-Parser
├── codegen.py            # Gechunkter Lean-4-Codegenerator
├── report.py             # Markdown-Berichtsgenerator
└── cli.py                # Pipeline-CLI (`fetch`, `parse`, `codegen`, `audit`, `run`)
tests/                    # Pytest-Unit-Tests (XML-Parser & Verweisungs-Extraktion)
docs/images/              # Beleg-Screenshots von gesetze-im-internet.de
reports/                  # Audit-Berichte (DE/EN) und vollständiges JSON-Audit
```

---

## Schnellstart & Reproduktion

Voraussetzungen: **Lean 4** (`v4.36.0`, via `elan`) und **Python 3.10+** (keine externen Laufzeit-Abhängigkeiten; optional `uv` / `pytest` für Tests).

```powershell
# 1. Lean-4-Projekt inkl. aller 38 kompilierten Gesetze, Grundgesetz-Beweise
#    und aller 15 Fehler-Theoreme bauen & prüfen
lake build

# 2. Python-Unit-Tests ausführen
uv run --with pytest pytest -v

# 3. End-to-End auf den 20 Kerngesetzen (GG, BGB, StGB, ZPO, VwVfG, AO, EStG, ...)
python -m pipeline.cli run --preset core

# 4. Vollständiges Bundesrecht (alle ~6.153 Gesetze) laden, parsen & mit Lean 4 prüfen
python -m pipeline.cli run --all --workers 6 --skip-codegen
```

---

## Verwandte Projekte & Einordnung

`lean-german-law` ergänzt mehrere offene Initiativen rund um *Law as Code*, formale Verifikation und maschinenlesbares deutsches Recht:

- **[`lexifina/germany-law`](https://github.com/lexifina/germany-law):** Umfangreiches historisches Git-Archiv (Bund, 16 Länder, Rechtsprechung, Kommunen) mit Python-Schwachstellen-Detektoren für abgelaufene Fristen, veraltete Währungen und Bußgeldnormen (noch ohne Lean-Formalisierung; komplementär zu unserem gesetzesübergreifenden Lean-4-Struktur-Audit).
- **[`cool-japan/legalis`](https://github.com/cool-japan/legalis) (*Legalis-RS*):** Rust-Framework mit optionalem Z3-SMT-Solver für Gesetzessimulationen, u. a. mit deutschem Modul (`jurisdictions/de/` für Ausschnitte aus BGB, GmbHG, HGB und GG).
- **[`CatalaLang/catala`](https://github.com/CatalaLang/catala):** Literarische Programmiersprache (Inria) für *Rules as Code* im Steuer- und Sozialrecht mit formalem Verifikations-Backend.
- **[`jhhuh/deontic`](https://github.com/jhhuh/deontic):** Experimentelle Formalisierung kleiner BGB-Fragmente in Agda (deontische Logik).
- **[`digitalservicebund`](https://github.com/digitalservicebund) (DigitalService des Bundes) & [`bundestag/gesetze`](https://github.com/bundestag/gesetze):** Offene Infrastruktur des Bundes (Digitalcheck, Rechtsinformationsportal, `LegalDocML.de` / `eNorm`) sowie versionierter Git-Mirror der Bundesgesetze.
- **[`Klotzkette/claude-fuer-deutsches-recht`](https://github.com/Klotzkette/claude-fuer-deutsches-recht):** Deutsche Legal-AI-Skill-Sammlung mit Fokus auf Quellenhygiene gegen `gesetze-im-internet.de`.

---

## Lizenz
Dieses Projekt steht unter der [MIT-Lizenz](LICENSE). Die amtlichen Gesetzestexte des Bundesrechts sind als amtliche Werke nach § 5 Abs. 1 UrhG gemeinfrei. Keine Rechtsberatung.
