# Confirmed Live Structural Bugs in German Federal Law (`lean-german-law`)

> **[Deutsche Version → bestaetigte_fehler.md](bestaetigte_fehler.md)** | **[Main README (DE) → ../README.md](../README.md)** | **[README (EN) → ../README.en.md](../README.en.md)**
>
> *Transparency note: The pipeline, Lean 4 verifier, formal proofs, analysis, and cross-checks against official sources (`gesetze-im-internet.de` & `recht.bund.de`) were performed by **Gemini 4 Neon**; only a few top examples were spot-checked by the repo author in the browser (no human lawyer review).*

All defects listed below were discovered automatically by the Lean 4 structural verifier (`german-law-lint`) over all **6,153** consolidated federal statutes from [`gesetze-im-internet.de`](https://www.gesetze-im-internet.de/) (snapshot: **December 2026**), verified by **Gemini 4 Neon** against both the raw official XML and the signed **Federal Law Gazette PDFs (`recht.bund.de`)** (with only a few top examples spot-checked by the repo author in the browser), and encoded as **22 machine-checked Lean 4 theorems** in [`GermanLaw/ConfirmedFaults.lean`](../GermanLaw/ConfirmedFaults.lean) (zero `sorry`).

None of these are transitional grandfather clauses (*Übergangsvorschriften*) or explicitly dated static references — every item below is a **live, dynamic statutory provision** pointing to a nonexistent paragraph, phantom section, or repealed norm.

---

## Impact Ranking (Ordered by Potential Real-World Legal & Practical Impact)

- **🔴 High Impact (Unenforceable live fines under Art. 103 Abs. 2 GG / legally inoperable core-code provisions):**
  1. [`EnWG § 95 Abs. 1 Nr. 4c`](https://www.gesetze-im-internet.de/enwg_2005/__95.html) → cites [`§ 35h Abs. 7`](https://www.gesetze-im-internet.de/enwg_2005/__35h.html) instead of live [`§ 35j Abs. 7`](https://www.gesetze-im-internet.de/enwg_2005/__35j.html) (unauthorized L-Gas→H-Gas storage conversion / capacity reduction cannot be fined)
  2. [`AO § 31b Abs. 3a`](https://www.gesetze-im-internet.de/ao_1977/__31b.html) → nonexistent [`GwG § 50c`](https://www.gesetze-im-internet.de/gwg_2017/index.html) (inoperable taxpayer-data disclosure mandate under strict tax secrecy `§ 30 AO`)
  3. [`TierSchNutztV § 44 Nr. 44b`](https://www.gesetze-im-internet.de/tierschnutztv/__44.html) → cites [`§ 35 Abs. 7`](https://www.gesetze-im-internet.de/tierschnutztv/__35.html) instead of live [`§ 35a Abs. 7`](https://www.gesetze-im-internet.de/tierschnutztv/__35a.html) (unenforceable animal-welfare fine)
  4. [`BMG § 54 Abs. 2 Nr. 5`](https://www.gesetze-im-internet.de/bmg/__54.html) → cites [`§ 28 Abs. 4`](https://www.gesetze-im-internet.de/bmg/__28.html) instead of live [`§ 28 Abs. 3`](https://www.gesetze-im-internet.de/bmg/__28.html) (unenforceable up-to-€1,000 fine for inland-waterway shipowners)
- **🟠 Moderate Impact (Fresh 2026 drafting errors & litigable procedural uncertainty):**
  5. [`FStrG § 17b Abs. 7`](https://www.gesetze-im-internet.de/fstrg/__17b.html) & [`§ 17e`](https://www.gesetze-im-internet.de/fstrg/__17e.html) → [`VwVfG § 74 Abs. 7`](https://www.gesetze-im-internet.de/vwvfg/__74.html) *(moved to [`§ 74b`](https://www.gesetze-im-internet.de/vwvfg/__74b.html))*, plus [`BBergG § 57e`](https://www.gesetze-im-internet.de/bbergg/__57e.html), [`EnWG § 43a`](https://www.gesetze-im-internet.de/enwg_2005/__43a.html), [`LuftVG § 10`](https://www.gesetze-im-internet.de/luftvg/__10.html) → [`VwVfG § 73 Abs. 6, 8, 9`](https://www.gesetze-im-internet.de/vwvfg/__73.html) (infrastructure *Planfeststellung* after July 2026 reform)
  6. [`BBergG § 120a Abs. 2`](https://www.gesetze-im-internet.de/bbergg/__120a.html) & [`WHG § 99b Abs. 2`](https://www.gesetze-im-internet.de/whg_2009/__99b.html) → nonexistent [`BImSchG § 65 Abs. 3`](https://www.gesetze-im-internet.de/bimschg/__65.html) (twin Oct 2026 off-by-one errors in `BGBl. 2026 I Nr. 304`)
  7. [`BBhV § 38f`](https://www.gesetze-im-internet.de/bbhv/__38f.html) & [`§ 39b`](https://www.gesetze-im-internet.de/bbhv/__39b.html) → repealed [`SGB XI § 38a`](https://www.gesetze-im-internet.de/sgb_11/index.html) *(moved to [`§§ 45f–45h`](https://www.gesetze-im-internet.de/sgb_11/__45f.html))* (active federal civil-service healthcare ordinance)
  8. [`ALG § 36 Abs. 1`](https://www.gesetze-im-internet.de/alg/__36.html) & [`AufAG § 1 Abs. 1`](https://www.gesetze-im-internet.de/aufag/__1.html) → future [`SGB V § 44c`](https://www.gesetze-im-internet.de/sgb_5/index.html) (effective 1 Jan 2028)
  9. [`ÜSchuldStatG § 5 Abs. 2 Nr. 3`](https://www.gesetze-im-internet.de/_schuldstatg/__5.html) → nonexistent [`SGB XII § 11 Abs. 5 Satz 2`](https://www.gesetze-im-internet.de/sgb_12/__11.html) (should be `Abs. 4 Satz 2`)
- **🟡 Low Practical Impact (Dead fine clauses whose duties were also repealed, dead triggers/delegations & legacy rot):**
  10. `EnSiG § 30 Abs. 2` → `EnWG §§ 50a–50d`; `BAFinBefugV § 1` → `WpHG § 102`; `BeitrVV § 2 Abs. 3` → `SGB IV § 134`
  11. Dead fine clauses: `KSpG § 43 Abs. 1 Nr. 16d` → `§ 33 Abs. 5` (€100k fine cap), `PAngV 2022 § 20 Nr. 1` → `§ 18` (Oct 2026), `WpHG § 120 Abs. 8 Nr. 122` → `§ 82 Abs. 11`, `BörsG § 50 Abs. 1 Nr. 22` → `§ 26e`, `EnWG § 95 Abs. 1 Nr. 5d` → `§ 50f`, `EIGV § 41` → `§ 38`, `EnergieStV § 111` → `§ 101`
  12. Legacy rot: `BLG § 34` → `BGB §§ 202–225` & `§ 209` (since 2002); `AVBFernwärmeV § 34` → `HGB § 4` (since 1998); `AO § 180` → `BewG § 118`
  13. Officially logged defects: 28 unexecutable amendments & 1 XML date inversion (`AMVerkRV`)

---

## Part I — Recent 2024–2026 Drafting & Reform Bugs

### 1. Twin Off-by-One Paragraph Bug Inside the Same October 2026 Act (`BBergG § 120a Abs. 2` & `WHG § 99b Abs. 2` → `BImSchG § 65 Abs. 3`)
- **Lean 4 witnesses:**
  - `GermanLaw.ConfirmedFaults.bug_bbergg_120a_cites_nonexistent_bimschg_65_abs3`
  - `GermanLaw.ConfirmedFaults.bug_whg_99b_cites_nonexistent_bimschg_65_abs3`
- **Official Federal Law Gazette:** EU Industrial Emissions Directive 2.0 (Directive (EU) 2024/1785) Transposition Act of 13 October 2026 — [BGBl. 2026 I Nr. 304](https://www.recht.bund.de/bgbl/1/2026/304/VO.html) ([official PDF](https://www.recht.bund.de/bgbl/1/2026/304/regelungstext.pdf?__blob=publicationFile&v=1)).
- **Target (p. 16 of Gazette PDF, Art. 1 Nr. 42):** [`BImSchG § 65`](https://www.gesetze-im-internet.de/bimschg/__65.html) (`BJNR007210974BJNE007507130`, *Schadensersatz*) **only has two paragraphs: `(1)` (liability) and `(2)` (3-year statute of limitations).** There is no `§ 65 Absatz 3 BImSchG`.
- **Source 1a (p. 40 of Gazette PDF, Art. 4 Nr. 10):** [`BBergG § 120a`](https://www.gesetze-im-internet.de/bbergg/__120a.html) (`BJNR013100980BJNE025600125`):
  > *(2) § 65 Absatz 3 des Bundes-Immissionsschutzgesetzes ist entsprechend anzuwenden.*
- **Source 1b (p. 26 of Gazette PDF, Art. 2 Nr. 11):** [`WHG § 99b`](https://www.gesetze-im-internet.de/whg_2009/__99b.html) (*Schadensersatz*):
  > *(2) Für die Verjährung von Schadensersatzansprüchen nach Absatz 1 ist § 65 Absatz 3 des Bundes-Immissionsschutzgesetzes entsprechend anzuwenden.*
- **Root cause:** All three provisions were enacted in the exact same October 2026 statute. The explicit phrasing *"Für die Verjährung…"* in `WHG § 99b Abs. 2` proves beyond doubt that both cross-references intended **`§ 65 Absatz 2 BImSchG`**.

![Side-by-side comparison: § 65 BImSchG (paragraphs 1 and 2 only) vs. § 120a Abs. 2 BBergG (citing § 65 Absatz 3 BImSchG)](../docs/images/bug_bbergg_120a_vs_bimschg_65.jpg)

---

### 2. Half-Updated Section After the July 2026 `VwVfG § 74` Split (`FStrG § 17b Abs. 7` & `§ 17e` → `VwVfG § 74 Abs. 7`)
- **Lean 4 witness:** `GermanLaw.ConfirmedFaults.bug_fstrg_17b_cites_nonexistent_vwvfg_74_abs7`
- **Official Federal Law Gazette:** Infrastruktur-Zukunftsgesetz of 22 July 2026 — [BGBl. 2026 I Nr. 224](https://www.recht.bund.de/bgbl/1/2026/224/VO.html) ([official PDF](https://www.recht.bund.de/bgbl/1/2026/224/regelungstext.pdf?__blob=publicationFile&v=1), Art. 4 Nr. 15, p. 13).
- **Source:** [`FStrG § 17b`](https://www.gesetze-im-internet.de/fstrg/__17b.html) (`BJNR009030953BJNE004611119`):
  - **Absatz (4)** *was* updated to cite `§ 74b des Verwaltungsverfahrensgesetzes`.
  - **Absatz (7)** — three paragraphs later in the exact same section — was missed and still reads:
    > *(7) Die Absätze 5 und 6 gelten entsprechend für die Entscheidung nach § 74 Absatz 7 des Verwaltungsverfahrensgesetzes.*
  - ([`FStrG § 17e`](https://www.gesetze-im-internet.de/fstrg/__17e.html) also retains a stale reference to `§ 74 Absatz 7 VwVfG`.)
- **Target:** [`VwVfG § 74`](https://www.gesetze-im-internet.de/vwvfg/__74.html) (`BJNR012530976BJNE009407131`, amended July 2026) **now only has paragraphs `(1)`–`(6)`**; former `Abs. 7` moved to new [`§ 74b VwVfG`](https://www.gesetze-im-internet.de/vwvfg/__74b.html).

![Side-by-side comparison: § 74 VwVfG (ends at Abs. 6) vs. § 17b FStrG (Abs. 4 cites § 74b VwVfG while Abs. 7 still cites § 74 Absatz 7 VwVfG)](../docs/images/bug_fstrg_17b_vs_vwvfg_74.jpg)

---

### 3. Infrastructure-Law Cascade After the July 2026 `VwVfG § 73` Restructuring (`BBergG`, `EnWG`, `LuftVG`, `MBPlG` → `VwVfG § 73 Abs. 6, 8, 9`)
- **Lean 4 witnesses:**
  - `GermanLaw.ConfirmedFaults.bug_bbergg_57e_cites_nonexistent_vwvfg_73_abs6`
  - `GermanLaw.ConfirmedFaults.bug_enwg_43a_cites_nonexistent_vwvfg_73_abs6_and_9`
- **Target:** [`VwVfG § 73`](https://www.gesetze-im-internet.de/vwvfg/__73.html) (*Anhörungsverfahren*, `BJNR012530976BJNE009306131`) was shortened in July 2026 ([BGBl. 2026 I Nr. 199](https://www.recht.bund.de/bgbl/1/2026/199/VO.html) / [Nr. 224](https://www.recht.bund.de/bgbl/1/2026/224/VO.html)) from **9 paragraphs down to 4 (`(1)`–`(4)`)**, moving the *Erörterungstermin* into new `§ 73b VwVfG`.
- **Broken live references across major infrastructure codes:**
  - [`BBergG § 57e Abs. 8`](https://www.gesetze-im-internet.de/bbergg/__57e.html) (amended Oct 13, 2026 — *after* the VwVfG reform!): cites `§ 73 Absatz 6 VwVfG`
  - `EnWG § 43a Abs. 8` & `§ 43d`: cite `§ 73 Absatz 6` and `§ 73 Absatz 9 VwVfG`
  - `LuftVG § 10`: cites `§ 73 Abs. 8 Satz 1 & 2` and `§ 73 Abs. 9 VwVfG`
  - `MBPlG § 2`: cites `§ 73 Absatz 6` and `§ 73 Absatz 9 VwVfG`

### 4. Phantom Anti-Money-Laundering Authority in Germany's Fiscal Code (`AO § 31b Abs. 3a` → `GwG § 50c`)
- **Lean 4 witnesses:**
  - `GermanLaw.ConfirmedFaults.bug_ao_31b_cites_nonexistent_gwg_50c`
  - `GermanLaw.ConfirmedFaults.bug_gwg_2017_has_unexecutable_amendment`
- **Source:** [`AO § 31b Abs. 3a`](https://www.gesetze-im-internet.de/ao_1977/__31b.html) (`BJNR006130976BJNE052313123`, re-promulgated Jan 2025, amended Oct 2026) mandates twice that tax offices transmit taxpayer data to *"einer Koordinierenden Stelle eines Landes nach § 50c des Geldwäschegesetzes"*.
- **Target:** **`§ 50c GwG` does not exist.** `GwG 2017` itself carries an official `Sonst` note: `Änderung durch Art. 41 Nr. 1 G v. 2.12.2024 I Nr. 387 mWv 6.12.2024 ist nicht ausführbar, da § 50c nicht vorhanden ist`.

### 5. Care-Reform Orphan in Federal Civil Service Healthcare (`BBhV § 38f` & `§ 39b` → `SGB XI § 38a`)
- **Lean 4 witness:** `GermanLaw.ConfirmedFaults.bug_bbhv_38f_cites_missing_sgb11_38a`
- **Source:** [`BBhV § 38f`](https://www.gesetze-im-internet.de/bbhv/__38f.html) (`BJNR032600009BJNE009000116`, amended Oct 2025) and `BBhV § 39b` grant benefits under `§ 38a Abs. 1 & 2 SGB XI`.
- **Target:** **`§ 38a SGB XI` was repealed** and relocated to `§§ 45f–45h SGB XI`.

### 6. Staggered Effective-Date Desynchronization (`ALG § 36` & `AufAG § 1` → `SGB V § 44c`, Effective 2028)
- **Source:** `ALG § 36 Abs. 1` (`BJNR189100994BJNE011315126`, amended `Art. 7b G v. 24.7.2026 I Nr. 228`) and `AufAG § 1 Abs. 1` already cite `§ 44c Abs. 1 Satz 1` and `§ 44c Abs. 4 SGB V` (*Teilarbeitsunfähigkeit*) in live 2026 consolidated text.
- **Target:** `§ 44c SGB V` does not enter into force until **1 January 2028**, leaving a ~17-month dangling reference window.

---

## Part II — Dead Statutory Triggers, Delegations & Off-by-One References

### 7. Dead Energy-Crisis Trigger (`EnSiG § 30 Abs. 2` → `EnWG §§ 50a–50d`)
- **Lean 4 witness:** `GermanLaw.ConfirmedFaults.bug_ensig_30_cites_repealed_enwg_50a`
- `EnSiG § 30 Abs. 2 Nr. 2 & 3` (`BJNR036810974BJNE003903128`, amended March 2026) defines an imminent energy crisis via power-plant callups (`§§ 50a bis 50d EnWG`), which are **`(weggefallen)`** (`BJNR197010005BJNE029602377`).

### 8. Rulemaking Delegation & Social Contribution Formula Pointing to Repealed Norms
- **Lean 4 witnesses:** `bug_bafinbefugv_1_cites_repealed_wphg_102`, `bug_beitrvv_2_cites_repealed_sgb4_134`
- **`BAFinBefugV § 1 Nr. 1`** (amended March 2026): delegates rulemaking authority to BaFin under repealed `§ 102 Abs. 1 Satz 3 WpHG` (`BJNR174910994BJNE007909129`).
- **`BeitrVV § 2 Abs. 3`** (amended Dec 2025): specifies a full contribution calculation formula exclusively for repealed `§ 134 SGB IV` (`BJNR138450976BJNE028801126`).

### 9. Off-by-One Paragraph Reference in Debt Statistics (`ÜSchuldStatG § 5 Abs. 2 Nr. 3` → `SGB XII § 11 Abs. 5 Satz 2`)
- **Lean 4 witness:** `GermanLaw.ConfirmedFaults.bug_ueschuldstatg_5_cites_nonexistent_sgb12_11_abs5`
- `ÜSchuldStatG § 5 Abs. 2 Nr. 3` (`BJNR308300011BJNE000501125`) cites `§ 11 Abs. 5 Satz 2 SGB XII`; `SGB XII § 11` only has paragraphs **`(1)`–`(4)`** (debt counseling is in **`§ 11 Abs. 4 Satz 2 SGB XII`**).

---

## Part III — Classic Long-Standing Statutory Rot in Live Federal Law

### 10. Three High-Impact Legacy Broken References
- **`AO § 180 Abs. 1 Nr. 3` → `BewG § 118`** (`bug_ao_180_cites_repealed_bewg_118`): Re-promulgated Jan 2025, Germany's Fiscal Code still cites repealed `§ 118 BewG` (`(XXXX) §§ 110 bis 120`).
- **`AVBFernwärmeV § 34 Abs. 1` → `HGB § 4`** (`bug_avbfernwaermev_34_cites_repealed_hgb_4`): Live federal District Heating Ordinance still defines court jurisdiction via `§ 4 HGB`, **repealed in 1998**.
- **`BLG § 34 Abs. 1` → `BGB §§ 202–225` & `§ 209`** (`bug_blg_34_cites_repealed_bgb_225`): Live Federal Requisitioning Act cites repealed `§ 225 BGB` (`(XXXX) §§ 219 bis 225`) AND cites `§ 209 BGB` for *Klageerhebung* (which moved to `§ 204 Abs. 1 Nr. 1 BGB` in **2002**, while `§ 209 BGB` became *Wirkung der Hemmung*).

---

## Part IV — Officially Unexecutable Amendments & Metadata Bugs
- **28 unexecutable legislative amendments** (`"nicht ausführbar"`) detected across federal law.
- **1 XML metadata chronology inversion:** `AMVerkRV` lists re-promulgation (`1988-09-24`) two months before its own `<ausfertigung-datum>` (`1988-11-24`).

---

## Part V — Confirmed Broken Administrative-Fine Provisions (`brokenSanctionRef`, Art. 103 Abs. 2 GG)

All fine provisions below point to repealed norms or nonexistent paragraphs and are formally proved in [`GermanLaw/ConfirmedFaults.lean`](../GermanLaw/ConfirmedFaults.lean):

- **[`PAngV 2022 § 20 Nr. 1`](https://www.gesetze-im-internet.de/pangv_2022/__20.html) → `PAngV § 18` (`(weggefallen)`):** repealed 19 Oct 2026 (`Art. 3 G v. 19.10.2026 I Nr. 314`) while § 20 Nr. 1 still fines violations *"entgegen § 18"* (`sanction_pangv_20_cites_repealed_18`).
- **[`KSpG § 43 Abs. 1 Nr. 16d`](https://www.gesetze-im-internet.de/kspg/__43.html) → `KSpG § 33 Abs. 5 Satz 1` (nonexistent):** `§ 33 KSpG` only has paragraphs **(1)–(4)** (`sanction_kspg_43_cites_nonexistent_33_abs5`).
- **[`WpHG § 120 Abs. 8 Nr. 122`](https://www.gesetze-im-internet.de/wphg/__120.html) → `WpHG § 82 Abs. 11` (nonexistent):** `§ 82 WpHG` ends at **(9)** (`sanction_wphg_120_cites_nonexistent_82_abs11`).
- **[`BMG § 54 Abs. 2 Nr. 5`](https://www.gesetze-im-internet.de/bmg/__54.html) → `BMG § 28 Abs. 4` (nonexistent):** `§ 28 BMG` only has paragraphs **(1)–(3)** (`sanction_bmg_54_cites_nonexistent_28_abs4`).
- **[`EnWG § 95 Abs. 1 Nr. 4c & 5d`](https://www.gesetze-im-internet.de/enwg_2005/__95.html) → `EnWG § 35h Abs. 7` (only `(1)`–`(3)`) & `EnWG § 50f` (`(weggefallen)`):** (`sanction_enwg_95_cites_nonexistent_35h_abs7`, `sanction_enwg_95_cites_repealed_50f`).
- **[`BörsG § 50 Abs. 1 Nr. 22`](https://www.gesetze-im-internet.de/b_rsg_2007/__50.html) → `BörsG § 26e Satz 1` (`(weggefallen)`):** (`sanction_boersg_50_cites_repealed_26e`).
- Additional verified hits in `structural_audit.json`: `EIGV § 41 Nr. 5` → repealed `EIGV § 38 Abs. 3`, `EnergieStV § 111 Nr. 2` → repealed `EnergieStV § 101 Abs. 4`, `AWaffV § 34 Nr. 11` → repealed `AWaffV § 12`, `TierSchNutztV § 44 Nr. 44b` → nonexistent `TierSchNutztV § 35 Abs. 7`.
