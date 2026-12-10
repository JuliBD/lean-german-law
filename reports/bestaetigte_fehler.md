# Bestätigte strukturelle Fehler im geltenden Bundesrecht (`lean-german-law`)

> **[English version → confirmed_bugs.md](confirmed_bugs.md)** | **[Haupt-README → ../README.md](../README.md)**
>
> *Transparenzhinweis: Pipeline, Lean-4-Verifier, formale Beweise, Auswertung und der Abgleich gegen die amtlichen Quellen (`gesetze-im-internet.de` & `recht.bund.de`) wurden von **Gemini 4 Neon** durchgeführt; vom Repo-Autor selbst wurden nur wenige Top-Beispiele stichprobenartig im Browser gegengecheckt (keine Prüfung durch menschliche Juristen).*

Alle nachfolgend aufgeführten Fehler wurden automatisiert durch den Lean-4-Struktur-Verifier (`german-law-lint`) über sämtliche **6.153** konsolidierten Bundesgesetze und Rechtsverordnungen von [`gesetze-im-internet.de`](https://www.gesetze-im-internet.de/) (Stand: **Dezember 2026**) entdeckt, von **Gemini 4 Neon** direkt gegen die amtlichen XML-Daten sowie die verkündeten **Bundesgesetzblatt-PDFs (`recht.bund.de`)** gegengeprüft (mit wenigen manuellen Stichproben des Repo-Autors im Browser) und als **maschinengeprüfte Lean-4-Theoreme** in [`GermanLaw/ConfirmedFaults.lean`](../GermanLaw/ConfirmedFaults.lean) (22 Theoreme, 0 `sorry`) hinterlegt.

Keiner dieser Befunde ist eine Übergangsvorschrift (*Altfallregelung*) oder eine ausdrücklich statische Alt-Verweisung — jeder Punkt ist eine **geltende, dynamische Rechtsvorschrift**, die auf einen nicht existierenden Absatz, einen Phantom-Paragraphen oder eine weggefallene Norm verweist.

---

## Impact-Ranking (nach potenzieller praktischer & rechtlicher Auswirkung)

- **🔴 Hohe Auswirkung (nicht durchsetzbare Bußgelder nach Art. 103 Abs. 2 GG / rechtlich leerlaufende Kernnormen):**
  1. [`EnWG § 95 Abs. 1 Nr. 4c`](https://www.gesetze-im-internet.de/enwg_2005/__95.html) → [`§ 35h Abs. 7`](https://www.gesetze-im-internet.de/enwg_2005/__35h.html) statt geltendem [`§ 35j Abs. 7`](https://www.gesetze-im-internet.de/enwg_2005/__35j.html) (Gasspeicher-Umstellung L-Gas/H-Gas faktisch unbebußbar)
  2. [`AO § 31b Abs. 3a`](https://www.gesetze-im-internet.de/ao_1977/__31b.html) → nicht existierender [`GwG § 50c`](https://www.gesetze-im-internet.de/gwg_2017/index.html) (Datenübermittlungspflicht im Steuerrecht ohne Zielnorm)
  3. [`TierSchNutztV § 44 Nr. 44b`](https://www.gesetze-im-internet.de/tierschnutztv/__44.html) → [`§ 35 Abs. 7`](https://www.gesetze-im-internet.de/tierschnutztv/__35.html) statt geltendem [`§ 35a Abs. 7`](https://www.gesetze-im-internet.de/tierschnutztv/__35a.html) (Tierschutz-Bußgeldlücke)
  4. [`BMG § 54 Abs. 2 Nr. 5`](https://www.gesetze-im-internet.de/bmg/__54.html) → [`§ 28 Abs. 4`](https://www.gesetze-im-internet.de/bmg/__28.html) statt geltendem [`§ 28 Abs. 3`](https://www.gesetze-im-internet.de/bmg/__28.html) (Bußgeldlücke Binnenschiffseigner, bis 1.000 €)
- **🟠 Mittlere Auswirkung (aktuelle 2026-Redaktionsversehen & verfahrensrechtliche Unsicherheit):**
  5. [`FStrG § 17b Abs. 7`](https://www.gesetze-im-internet.de/fstrg/__17b.html) & [`§ 17e`](https://www.gesetze-im-internet.de/fstrg/__17e.html) → [`VwVfG § 74 Abs. 7`](https://www.gesetze-im-internet.de/vwvfg/__74.html) *(neu: [`§ 74b`](https://www.gesetze-im-internet.de/vwvfg/__74b.html))* sowie [`BBergG § 57e`](https://www.gesetze-im-internet.de/bbergg/__57e.html), [`EnWG § 43a`](https://www.gesetze-im-internet.de/enwg_2005/__43a.html), [`LuftVG § 10`](https://www.gesetze-im-internet.de/luftvg/__10.html) → [`VwVfG § 73 Abs. 6, 8, 9`](https://www.gesetze-im-internet.de/vwvfg/__73.html) (Planfeststellungsrecht nach Juli-2026-Reform)
  6. [`BBergG § 120a Abs. 2`](https://www.gesetze-im-internet.de/bbergg/__120a.html) & [`WHG § 99b Abs. 2`](https://www.gesetze-im-internet.de/whg_2009/__99b.html) → nicht existierender [`BImSchG § 65 Abs. 3`](https://www.gesetze-im-internet.de/bimschg/__65.html) (doppeltes Off-by-One-Versehen in `BGBl. 2026 I Nr. 304`, Okt. 2026)
  7. [`BBhV § 38f`](https://www.gesetze-im-internet.de/bbhv/__38f.html) & [`§ 39b`](https://www.gesetze-im-internet.de/bbhv/__39b.html) → aufgehobener [`SGB XI § 38a`](https://www.gesetze-im-internet.de/sgb_11/index.html) *(neu: [`§§ 45f–45h`](https://www.gesetze-im-internet.de/sgb_11/__45f.html))* (Bundesbeihilfe)
  8. [`ALG § 36 Abs. 1`](https://www.gesetze-im-internet.de/alg/__36.html) & [`AufAG § 1 Abs. 1`](https://www.gesetze-im-internet.de/aufag/__1.html) → erst ab 1.1.2028 geltender [`SGB V § 44c`](https://www.gesetze-im-internet.de/sgb_5/index.html)
  9. [`ÜSchuldStatG § 5 Abs. 2 Nr. 3`](https://www.gesetze-im-internet.de/_schuldstatg/__5.html) → nicht existierender [`SGB XII § 11 Abs. 5 Satz 2`](https://www.gesetze-im-internet.de/sgb_12/__11.html) (gemeint: `Abs. 4 Satz 2`)
- **🟡 Geringe praktische Auswirkung (tote Bußgeldtatbestände ohne fortbestehende Grundpflicht, tote Ermächtigungen & Altlasten):**
  10. `EnSiG § 30 Abs. 2` → `EnWG §§ 50a–50d`; `BAFinBefugV § 1` → `WpHG § 102`; `BeitrVV § 2 Abs. 3` → `SGB IV § 134`
  11. Tote Bußgeldnormen: `KSpG § 43 Abs. 1 Nr. 16d` → `§ 33 Abs. 5` (100.000 €-Rahmen), `PAngV 2022 § 20 Nr. 1` → `§ 18` (Okt. 2026), `WpHG § 120 Abs. 8 Nr. 122` → `§ 82 Abs. 11`, `BörsG § 50 Abs. 1 Nr. 22` → `§ 26e`, `EnWG § 95 Abs. 1 Nr. 5d` → `§ 50f`, `EIGV § 41` → `§ 38`, `EnergieStV § 111` → `§ 101`
  12. Altlasten: `BLG § 34` → `BGB §§ 202–225` & `§ 209` (seit 2002); `AVBFernwärmeV § 34` → `HGB § 4` (seit 1998); `AO § 180` → `BewG § 118`
  13. Amtliche Defekte: 28 *nicht ausführbare* Änderungen & 1 Metadaten-Datumsfehler (`AMVerkRV`)

---

## Teil I — Aktuelle Redaktionsversehen & Reformfehler (2024–2026)

### 1. Doppelter Off-by-One-Verweisungsfehler innerhalb desselben Oktober-2026-Gesetzes (`BBergG § 120a Abs. 2` & `WHG § 99b Abs. 2` → `BImSchG § 65 Abs. 3`)
- **Lean-4-Theoreme:**
  - `GermanLaw.ConfirmedFaults.bug_bbergg_120a_cites_nonexistent_bimschg_65_abs3`
  - `GermanLaw.ConfirmedFaults.bug_whg_99b_cites_nonexistent_bimschg_65_abs3`
- **Amtliches Verkündungsblatt:** Gesetz zur Umsetzung der Richtlinie (EU) 2024/1785 (Industrieemissions-Richtlinie / IED 2.0) vom 13. Oktober 2026 — [BGBl. 2026 I Nr. 304](https://www.recht.bund.de/bgbl/1/2026/304/VO.html) ([PDF](https://www.recht.bund.de/bgbl/1/2026/304/regelungstext.pdf?__blob=publicationFile&v=1)).
- **Zielnorm (S. 16 der BGBl-PDF, Art. 1 Nr. 42):** [`BImSchG § 65`](https://www.gesetze-im-internet.de/bimschg/__65.html) (`BJNR007210974BJNE007507130`, *Schadensersatz*) besitzt **nur zwei Absätze**: **(1)** Haftung und **(2)** dreijährige Verjährungsfrist. Einen **Absatz 3** gibt es nicht.
- **Quellnorm 1a (S. 40 der BGBl-PDF, Art. 4 Nr. 10):** [`BBergG § 120a`](https://www.gesetze-im-internet.de/bbergg/__120a.html) (`BJNR013100980BJNE025600125`):
  > *(2) § 65 Absatz 3 des Bundes-Immissionsschutzgesetzes ist entsprechend anzuwenden.*
- **Quellnorm 1b (S. 26 der BGBl-PDF, Art. 2 Nr. 11):** [`WHG § 99b`](https://www.gesetze-im-internet.de/whg_2009/__99b.html) (*Schadensersatz*):
  > *(2) Für die Verjährung von Schadensersatzansprüchen nach Absatz 1 ist § 65 Absatz 3 des Bundes-Immissionsschutzgesetzes entsprechend anzuwenden.*
- **Ursache:** Beide Verweise wurden in demselben Artikelgesetz zusammen mit `§ 65 BImSchG` verabschiedet. Die ausdrückliche Formulierung *„Für die Verjährung…“* in `WHG § 99b Abs. 2` belegt eindeutig, dass sachlich **`§ 65 Absatz 2 BImSchG`** gemeint war.

![Gegenüberstellung: § 65 BImSchG (nur Absätze 1 und 2) vs. § 120a Abs. 2 BBergG (verweist auf § 65 Absatz 3 BImSchG)](../docs/images/bug_bbergg_120a_vs_bimschg_65.jpg)

---

### 2. Halb aktualisierter Paragraph nach Auslagerung von `VwVfG § 74 Abs. 7` (`FStrG § 17b Abs. 7` & `§ 17e` → `VwVfG § 74 Abs. 7`)
- **Lean-4-Theorem:** `GermanLaw.ConfirmedFaults.bug_fstrg_17b_cites_nonexistent_vwvfg_74_abs7`
- **Amtliches Verkündungsblatt:** Infrastruktur-Zukunftsgesetz vom 22. Juli 2026 — [BGBl. 2026 I Nr. 224](https://www.recht.bund.de/bgbl/1/2026/224/VO.html) ([PDF](https://www.recht.bund.de/bgbl/1/2026/224/regelungstext.pdf?__blob=publicationFile&v=1), Art. 4 Nr. 15, S. 13).
- **Zielnorm:** [`VwVfG § 74`](https://www.gesetze-im-internet.de/vwvfg/__74.html) (`BJNR012530976BJNE009407131`) endet seit Juli 2026 nach **Absatz (6)**; der frühere Absatz 7 (*Entfallen von Planfeststellung und Plangenehmigung*) wurde in den neuen [`§ 74b VwVfG`](https://www.gesetze-im-internet.de/vwvfg/__74b.html) überführt.
- **Quellnorm:** In [`FStrG § 17b`](https://www.gesetze-im-internet.de/fstrg/__17b.html) (`BJNR009030953BJNE004611119`) wurde **Absatz (4)** auf `§ 74b des Verwaltungsverfahrensgesetzes` aktualisiert — **Absatz (7)** desselben Paragraphen wurde jedoch übersehen:
  > *(7) Die Absätze 5 und 6 gelten entsprechend für die Entscheidung nach § 74 Absatz 7 des Verwaltungsverfahrensgesetzes.*
  (Auch [`FStrG § 17e`](https://www.gesetze-im-internet.de/fstrg/__17e.html) verweist noch auf `§ 74 Absatz 7 VwVfG`.)

![Gegenüberstellung: § 74 VwVfG (endet bei Abs. 6) vs. § 17b FStrG (Abs. 4 nennt § 74b VwVfG, Abs. 7 nennt noch § 74 Absatz 7 VwVfG)](../docs/images/bug_fstrg_17b_vs_vwvfg_74.jpg)

---

### 3. Infrastruktur-Verweisungskaskade nach Verkürzung von `VwVfG § 73` (`BBergG`, `EnWG`, `LuftVG`, `MBPlG` → `VwVfG § 73 Abs. 6, 8, 9`)
- **Lean-4-Theoreme:**
  - `GermanLaw.ConfirmedFaults.bug_bbergg_57e_cites_nonexistent_vwvfg_73_abs6`
  - `GermanLaw.ConfirmedFaults.bug_enwg_43a_cites_nonexistent_vwvfg_73_abs6_and_9`
- **Zielnorm:** [`VwVfG § 73`](https://www.gesetze-im-internet.de/vwvfg/__73.html) (*Anhörungsverfahren*, `BJNR012530976BJNE009306131`) wurde durch [BGBl. 2026 I Nr. 199](https://www.recht.bund.de/bgbl/1/2026/199/VO.html) / [Nr. 224](https://www.recht.bund.de/bgbl/1/2026/224/VO.html) von **9 auf 4 Absätze (`(1)`–`(4)`)** verkürzt (Erörterungstermin → `§ 73b VwVfG`).
- **Weiterhin auf entfallene Absätze verweisende Fachgesetze:**
  - [`BBergG § 57e Abs. 8`](https://www.gesetze-im-internet.de/bbergg/__57e.html) (zuletzt geändert am 13.10.2026 — *nach* der VwVfG-Reform!): verweist auf `§ 73 Absatz 6 VwVfG`
  - `EnWG § 43a Abs. 8` & `§ 43d`: verweisen auf `§ 73 Absatz 6` und `§ 73 Absatz 9 VwVfG`
  - `LuftVG § 10`: verweist auf `§ 73 Abs. 8 Satz 1 & 2` und `§ 73 Abs. 9 VwVfG`
  - `MBPlG § 2`: verweist auf `§ 73 Absatz 6` und `§ 73 Absatz 9 VwVfG`

---

### 4. Phantom-Behörde in der Abgabenordnung (`AO § 31b Abs. 3a` → `GwG § 50c`)
- **Lean-4-Theoreme:**
  - `GermanLaw.ConfirmedFaults.bug_ao_31b_cites_nonexistent_gwg_50c`
  - `GermanLaw.ConfirmedFaults.bug_gwg_2017_has_unexecutable_amendment`
- **Quellnorm:** [`AO § 31b Abs. 3a`](https://www.gesetze-im-internet.de/ao_1977/__31b.html) (`BJNR006130976BJNE052313123`, neugefasst Jan. 2025, geändert Okt. 2026) verpflichtet Finanzbehörden zweimal zur Datenübermittlung an *„eine Koordinierende Stelle eines Landes nach § 50c des Geldwäschegesetzes“*.
- **Zielnorm:** **`§ 50c GwG` existiert nicht.** Das `GwG 2017` selbst trägt den amtlichen Hinweis: `Änderung durch Art. 41 Nr. 1 G v. 2.12.2024 I Nr. 387 mWv 6.12.2024 ist nicht ausführbar, da § 50c nicht vorhanden ist`. Das parallele Gesetzesvorhaben zur Schaffung des `§ 50c GwG` kam nicht zustande, sodass die Datenübermittlungsnorm in der Abgabenordnung rechtlich ins Leere läuft.

---

### 5. Verwaist nach Pflegereform (`BBhV § 38f` & `§ 39b` → `SGB XI § 38a`)
- **Lean-4-Theorem:** `GermanLaw.ConfirmedFaults.bug_bbhv_38f_cites_missing_sgb11_38a`
- **Quellnorm:** [`BBhV § 38f`](https://www.gesetze-im-internet.de/bbhv/__38f.html) (`BJNR032600009BJNE009000116`, geändert Okt. 2025) und `BBhV § 39b` gewähren Leistungen für ambulant betreute Wohngruppen entsprechend `§ 38a Absatz 1` bzw. `Absatz 2 SGB XI`.
- **Zielnorm:** **`§ 38a SGB XI` wurde aufgehoben** und inhaltlich in die **`§§ 45f–45h SGB XI`** verlagert.

---

### 6. Inkrafttretens-Desynchronisation (`ALG § 36` & `AufAG § 1` → `SGB V § 44c`, erst ab 1.1.2028)
- **Quellnormen:** `ALG § 36 Abs. 1` (`BJNR189100994BJNE011315126`, geändert `Art. 7b G v. 24.7.2026 I Nr. 228`) und `AufAG § 1 Abs. 1` verweisen bereits im geltenden Text 2026 auf `§ 44c Absatz 1 Satz 1` bzw. `Absatz 4 SGB V` (*Teilarbeitsunfähigkeit*).
- **Zielnorm:** `§ 44c SGB V` tritt erst zum **1. Januar 2028** in Kraft und fehlt daher im geltenden `SGB V` für rund 17 Monate.

---

## Teil II — Tote Krisen-Auslöser, Verordnungsermächtigungen & Off-by-One-Verweise

### 7. Toter Energieknappheits-Auslöser (`EnSiG § 30 Abs. 2` → `EnWG §§ 50a–50d`)
- **Lean-4-Theorem:** `GermanLaw.ConfirmedFaults.bug_ensig_30_cites_repealed_enwg_50a`
- `EnSiG § 30 Abs. 2 Nr. 2 & 3` (`BJNR036810974BJNE003903128`, geändert März 2026) definiert drohende Energieknappheit über Kraftwerksabrufe nach `§§ 50a bis 50d EnWG` — diese sind **`(weggefallen)`** (`BJNR197010005BJNE029602377`).

### 8. Verordnungsermächtigung & Beitragsformel auf weggefallene Normen
- **Lean-4-Theoreme:** `bug_bafinbefugv_1_cites_repealed_wphg_102`, `bug_beitrvv_2_cites_repealed_sgb4_134`
- **`BAFinBefugV § 1 Nr. 1`** (geändert März 2026): ermächtigt die BaFin zum Erlass von Rechtsverordnungen nach `§ 102 Absatz 1 Satz 3 WpHG` — **`(weggefallen)`** (`BJNR174910994BJNE007909129`).
- **`BeitrVV § 2 Abs. 3`** (geändert Dez. 2025): enthält eine vollständige Berechnungsformel für *„Fälle des § 134 des Vierten Buches Sozialgesetzbuch“* — **`(weggefallen)`** (`BJNR138450976BJNE028801126`).

### 9. Off-by-One-Verweis in der Überschuldungsstatistik (`ÜSchuldStatG § 5 Abs. 2 Nr. 3` → `SGB XII § 11 Abs. 5 Satz 2`)
- **Lean-4-Theorem:** `GermanLaw.ConfirmedFaults.bug_ueschuldstatg_5_cites_nonexistent_sgb12_11_abs5`
- `ÜSchuldStatG § 5 Abs. 2 Nr. 3` (`BJNR308300011BJNE000501125`) erfasst Beratungen nach `§ 11 Absatz 5 Satz 2 SGB XII`.
- `SGB XII § 11` (`BJNR302300003BJNE001202126`) hat **nur die Absätze `(1)`–`(4)`**; die Schuldnerberatung steht in **`§ 11 Absatz 4 Satz 2 SGB XII`**.

---

## Teil III — Langjährige Alt-Verweise im geltenden Recht

### 10. Drei markante Altlasten
- **`AO § 180 Abs. 1 Nr. 3` → `BewG § 118`** (`bug_ao_180_cites_repealed_bewg_118`): Neugefasst Jan. 2025, verweist die Abgabenordnung weiterhin auf `§ 118 BewG` (weggefallen in `(XXXX) §§ 110 bis 120`).
- **`AVBFernwärmeV § 34 Abs. 1` → `HGB § 4`** (`bug_avbfernwaermev_34_cites_repealed_hgb_4`): Geltende Fernwärmeverordnung bestimmt den Gerichtsstand über *„die in § 4 des Handelsgesetzbuchs bezeichneten Gewerbetreibenden“* — `§ 4 HGB` (*Minderkaufleute*) wurde **1998 aufgehoben**.
- **`BLG § 34 Abs. 1` → `BGB §§ 202–225` & `§ 209`** (`bug_blg_34_cites_repealed_bgb_225`): Das Bundesleistungsgesetz verweist weiterhin auf das seit **2002** weggefallene `§ 225 BGB` (`(XXXX) §§ 219 bis 225`) sowie für die *Klageerhebung* auf `§ 209 BGB` — dieser regelt seit der Schuldrechtsreform 2002 jedoch die *Wirkung der Hemmung* (die Klageerhebung steht heute in `§ 204 Abs. 1 Nr. 1 BGB`).

---

## Teil IV — Amtlich nicht ausführbare Gesetzesänderungen & Metadaten-Fehler
- **28 als *„nicht ausführbar“* dokumentierte Änderungen** bundesweit (u. a. `ApoG`, `GwG 2017`, `BKrFQG 2020`, `EuropolG`, `DünenSchV`, `ArbSchG`, `BFDG` sowie mittelbare Änderung `Art. 154a Nr. 3 Buchst. a G v. 20.11.2019 I 1626` in über 12 Stammgesetzen).
- **1 XML-Metadaten-Datumsfehler:** `AMVerkRV` führt ein Neufassungsdatum (`1988-09-24`) zwei Monate *vor* dem eigenen `<ausfertigung-datum>` (`1988-11-24`).

---

## Teil V — Bestätigte defekte Bußgeldvorschriften (`brokenSanctionRef`, Art. 103 Abs. 2 GG)

Alle folgenden Bußgeldvorschriften verweisen auf weggefallene Paragraphen oder nicht existierende Absätze und sind in [`GermanLaw/ConfirmedFaults.lean`](../GermanLaw/ConfirmedFaults.lean) als maschinengeprüfte Lean-4-Theoreme bewiesen:

- **[`PAngV 2022 § 20 Nr. 1`](https://www.gesetze-im-internet.de/pangv_2022/__20.html) → `PAngV § 18` (`(weggefallen)`):** `§ 18` wurde am 19.10.2026 (`Art. 3 G v. 19.10.2026 I Nr. 314`) aufgehoben, wird aber in `§ 20 Nr. 1` weiterhin bebußt (`sanction_pangv_20_cites_repealed_18`).
- **[`KSpG § 43 Abs. 1 Nr. 16d`](https://www.gesetze-im-internet.de/kspg/__43.html) → `KSpG § 33 Abs. 5 Satz 1` (existiert nicht):** `§ 33 KSpG` hat nur die Absätze **(1)–(4)** (`sanction_kspg_43_cites_nonexistent_33_abs5`).
- **[`WpHG § 120 Abs. 8 Nr. 122`](https://www.gesetze-im-internet.de/wphg/__120.html) → `WpHG § 82 Abs. 11` (existiert nicht):** `§ 82 WpHG` endet bei Absatz **(9)** (`sanction_wphg_120_cites_nonexistent_82_abs11`).
- **[`BMG § 54 Abs. 2 Nr. 5`](https://www.gesetze-im-internet.de/bmg/__54.html) → `BMG § 28 Abs. 4` (existiert nicht):** `§ 28 BMG` hat nur die Absätze **(1)–(3)** (`sanction_bmg_54_cites_nonexistent_28_abs4`).
- **[`EnWG § 95 Abs. 1 Nr. 4c & 5d`](https://www.gesetze-im-internet.de/enwg_2005/__95.html) → `EnWG § 35h Abs. 7` (existiert nicht; nur `(1)`–`(3)`) & `EnWG § 50f` (`(weggefallen)`):** (`sanction_enwg_95_cites_nonexistent_35h_abs7`, `sanction_enwg_95_cites_repealed_50f`).
- **[`BörsG § 50 Abs. 1 Nr. 22`](https://www.gesetze-im-internet.de/b_rsg_2007/__50.html) → `BörsG § 26e Satz 1` (`(weggefallen)`):** (`sanction_boersg_50_cites_repealed_26e`).
- Weitere geprüfte Treffer im Roh-Audit: `EIGV § 41 Nr. 5` → `EIGV § 38 Abs. 3` (`(weggefallen)`), `EnergieStV § 111 Nr. 2` → `EnergieStV § 101 Abs. 4` (`(weggefallen)`), `AWaffV § 34 Nr. 11` → `AWaffV § 12` (`(weggefallen)`), `TierSchNutztV § 44 Nr. 44b` → `TierSchNutztV § 35 Abs. 7` (nur `(1)`–`(5)`).
