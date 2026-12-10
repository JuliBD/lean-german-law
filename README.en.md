# `lean-german-law` — Structural Formalization & Verification of German Federal Law in Lean 4

> **[Deutsche Hauptversion → README.md](README.md)** | **[Confirmed Bugs Dossier (EN) → reports/confirmed_bugs.md](reports/confirmed_bugs.md)** | **[Fehler-Dossier (DE) → reports/bestaetigte_fehler.md](reports/bestaetigte_fehler.md)**
>
> *Transparency note: This project (architecture, Python ingestion pipeline, Lean 4 ontology, verifier, proofs, and audit analysis) was built with **Gemini 4 Neon**. Verification itself is 100% deterministic (XML parsing + Lean 4 compiler). The confirmed findings below were verified by **Gemini 4 Neon** directly against official texts on `gesetze-im-internet.de` and the Federal Law Gazette (`recht.bund.de`); only a few top examples were spot-checked by the repo author in the browser (no human lawyer review).*

A **Lean 4** structural formalization and automated linter covering **100% of consolidated German federal law** (*Bundesrecht*) from official XML on [`gesetze-im-internet.de`](https://www.gesetze-im-internet.de/) (`gii-toc.xml` + `gii-norm.dtd`).

In a full-corpus run across all **6,153 federal statutes and ordinances** (**109,732 norms**, **15,564 hierarchy nodes**, **219,990 extracted cross-references**), the native Lean 4 verifier (`german-law-lint`) audits the entire federal corpus in **37 seconds** — surfacing genuine, previously unfixed **2026 drafting errors** verified directly against both `gesetze-im-internet.de` and the signed official **Federal Law Gazette PDFs (`recht.bund.de`)**.

---

## Highlight: Confirmed Bugs in Live German Federal Law (Dec 2026 Snapshot)

Every bug below was verified by **Gemini 4 Neon** against official XML and promulgated Federal Law Gazette PDFs (`recht.bund.de`) — with only a few top examples spot-checked by the repo author in the browser — and encoded as a **machine-checked Lean 4 theorem** in [`GermanLaw/ConfirmedFaults.lean`](GermanLaw/ConfirmedFaults.lean) (`native_decide`, zero `sorry`).

### Ranked by Potential Real-World Impact

| Impact | Rank | Provision / Broken Reference | Legal & Practical Impact |
| :---: | ---: | --- | --- |
| 🔴 **High** | 1 | [`EnWG § 95 Abs. 1 Nr. 4c`](https://www.gesetze-im-internet.de/enwg_2005/__95.html) → [`§ 35h Abs. 7`](https://www.gesetze-im-internet.de/enwg_2005/__35h.html) *(live duty is in [`§ 35j Abs. 7`](https://www.gesetze-im-internet.de/enwg_2005/__35j.html))* | **Unenforceable fine loophole (Art. 103 Abs. 2 GG):** Unauthorized L-Gas→H-Gas storage conversion / capacity reduction remains illegal, but the fine clause cites the wrong section and cannot be repaired against an operator |
| 🔴 **High** | 2 | [`AO § 31b Abs. 3a`](https://www.gesetze-im-internet.de/ao_1977/__31b.html) → [`GwG § 50c`](https://www.gesetze-im-internet.de/gwg_2017/index.html) *(does not exist in GwG)* | **Legally inoperable Tax Code provision:** Mandates taxpayer-data disclosure under strict tax secrecy (`§ 30 AO`) to a phantom AML authority |
| 🔴 **High** | 3 | [`TierSchNutztV § 44 Nr. 44b`](https://www.gesetze-im-internet.de/tierschnutztv/__44.html) → [`§ 35 Abs. 7`](https://www.gesetze-im-internet.de/tierschnutztv/__35.html) *(live duty is in [`§ 35a Abs. 7`](https://www.gesetze-im-internet.de/tierschnutztv/__35a.html))* | **Unenforceable animal-welfare fine** under Art. 103 Abs. 2 GG |
| 🔴 **High** | 4 | [`BMG § 54 Abs. 2 Nr. 5`](https://www.gesetze-im-internet.de/bmg/__54.html) → [`§ 28 Abs. 4`](https://www.gesetze-im-internet.de/bmg/__28.html) *(live duty is in [`§ 28 Abs. 3`](https://www.gesetze-im-internet.de/bmg/__28.html))* | **Unenforceable fine** (up to €1,000, Art. 103 Abs. 2 GG) for inland-waterway shipowners refusing registration-office disclosure orders |
| 🟠 **Moderate** | 5 | [`FStrG § 17b Abs. 7`](https://www.gesetze-im-internet.de/fstrg/__17b.html) / [`§ 17e`](https://www.gesetze-im-internet.de/fstrg/__17e.html) → [`VwVfG § 74 Abs. 7`](https://www.gesetze-im-internet.de/vwvfg/__74.html) *(moved to [`§ 74b`](https://www.gesetze-im-internet.de/vwvfg/__74b.html))* & [`BBergG § 57e`](https://www.gesetze-im-internet.de/bbergg/__57e.html) / [`EnWG § 43a`](https://www.gesetze-im-internet.de/enwg_2005/__43a.html) / [`LuftVG § 10`](https://www.gesetze-im-internet.de/luftvg/__10.html) → [`VwVfG § 73 Abs. 6, 8, 9`](https://www.gesetze-im-internet.de/vwvfg/__73.html) | **Procedural friction in infrastructure permitting (*Planfeststellung*)** for highways, grids, hydrogen storage, and airports after the July 2026 reform (`BGBl. 2026 I Nr. 224`) |
| 🟠 **Moderate** | 6 | [`BBergG § 120a Abs. 2`](https://www.gesetze-im-internet.de/bbergg/__120a.html) & [`WHG § 99b Abs. 2`](https://www.gesetze-im-internet.de/whg_2009/__99b.html) → [`BImSchG § 65 Abs. 3`](https://www.gesetze-im-internet.de/bimschg/__65.html) *(only Abs. 1–2)* | **Twin Oct 2026 off-by-one drafting errors in the same act** (`BGBl. 2026 I Nr. 304`) affecting health-damage limitation periods (*Verjährung*) |
| 🟠 **Moderate** | 7 | [`BBhV § 38f`](https://www.gesetze-im-internet.de/bbhv/__38f.html) & [`§ 39b`](https://www.gesetze-im-internet.de/bbhv/__39b.html) → [`SGB XI § 38a`](https://www.gesetze-im-internet.de/sgb_11/index.html) *(moved to [`§§ 45f–45h`](https://www.gesetze-im-internet.de/sgb_11/__45f.html))* | Active federal civil-service healthcare benefit ordinance citing a repealed Social Code norm |
| 🟠 **Moderate** | 8 | [`ALG § 36 Abs. 1`](https://www.gesetze-im-internet.de/alg/__36.html) & [`AufAG § 1 Abs. 1`](https://www.gesetze-im-internet.de/aufag/__1.html) → [`SGB V § 44c`](https://www.gesetze-im-internet.de/sgb_5/index.html) *(effective 1 Jan 2028)* | 17-month effective-date desynchronization for partial work-incapacity rules |
| 🟠 **Moderate** | 9 | [`ÜSchuldStatG § 5 Abs. 2 Nr. 3`](https://www.gesetze-im-internet.de/_schuldstatg/__5.html) → [`SGB XII § 11 Abs. 5 Satz 2`](https://www.gesetze-im-internet.de/sgb_12/__11.html) *(should be `Abs. 4 Satz 2`)* | Off-by-one legal basis for federal over-indebtedness statistical reporting |
| 🟡 **Low** | 10–14 | `EnSiG § 30`, `BAFinBefugV § 1`, `BeitrVV § 2`, `KSpG § 43`, `PAngV § 20`, `WpHG § 120`, `BörsG § 50`, `BLG § 34`, `AVBFernwärmeV § 34`, `AO § 180` + 28 unexecutable amendments | Dead fine clauses (underlying duties also repealed), dead triggers/delegations & legacy rot (full details in [`reports/confirmed_bugs.md`](reports/confirmed_bugs.md)) |

### 1. Off-by-One Drafting Error in an October 2026 Act (`BBergG § 120a` & `WHG § 99b` → nonexistent `BImSchG § 65 Abs. 3`)
In the **EU Industrial Emissions Directive (IED 2.0) Transposition Act** of 13 October 2026 ([BGBl. 2026 I Nr. 304](https://www.recht.bund.de/bgbl/1/2026/304/VO.html), [official PDF](https://www.recht.bund.de/bgbl/1/2026/304/regelungstext.pdf?__blob=publicationFile&v=1)):
- **Art. 1 Nr. 42 (p. 16):** [`§ 65 BImSchG`](https://www.gesetze-im-internet.de/bimschg/__65.html) (*Schadensersatz*) has **only two paragraphs**: **(1)** liability and **(2)** 3-year limitation period. There is no **Absatz 3**.
- **Art. 4 Nr. 10 (p. 40):** [`§ 120a Abs. 2 BBergG`](https://www.gesetze-im-internet.de/bbergg/__120a.html) reads: *„§ 65 Absatz 3 des Bundes-Immissionsschutzgesetzes ist entsprechend anzuwenden.“*
- **Art. 2 Nr. 11 (p. 26) — twin bug:** [`§ 99b Abs. 2 WHG`](https://www.gesetze-im-internet.de/whg_2009/__99b.html) explicitly states: *„Für die Verjährung von Schadensersatzansprüchen nach Absatz 1 ist § 65 Absatz 3 des Bundes-Immissionsschutzgesetzes entsprechend anzuwenden.“*

![Side-by-side comparison: § 65 BImSchG (paragraphs 1 and 2 only) vs. § 120a Abs. 2 BBergG (citing § 65 Absatz 3 BImSchG)](docs/images/bug_bbergg_120a_vs_bimschg_65.jpg)

- **Lean 4 proofs:** `bug_bbergg_120a_cites_nonexistent_bimschg_65_abs3`, `bug_whg_99b_cites_nonexistent_bimschg_65_abs3`

### 2. Half-Updated Section After the July 2026 `VwVfG § 74` Split (`FStrG § 17b Abs. 7` → removed `VwVfG § 74 Abs. 7`)
The **Infrastruktur-Zukunftsgesetz** of 22 July 2026 ([BGBl. 2026 I Nr. 224](https://www.recht.bund.de/bgbl/1/2026/224/VO.html), [official PDF](https://www.recht.bund.de/bgbl/1/2026/224/regelungstext.pdf?__blob=publicationFile&v=1)) shortened [`§ 74 VwVfG`](https://www.gesetze-im-internet.de/vwvfg/__74.html) from 7 to **6 paragraphs**, moving former Abs. 7 into new [`§ 74b VwVfG`](https://www.gesetze-im-internet.de/vwvfg/__74b.html).
- In [`§ 17b FStrG`](https://www.gesetze-im-internet.de/fstrg/__17b.html) (Art. 4 Nr. 15, p. 13), **Absatz (4)** was updated to **`§ 74b VwVfG`**.
- **Three paragraphs later in the exact same section**, **Absatz (7)** was missed and still cites the nonexistent **`§ 74 Absatz 7 VwVfG`** (as does [`§ 17e FStrG`](https://www.gesetze-im-internet.de/fstrg/__17e.html)).

![Side-by-side comparison: § 74 VwVfG (ends at Abs. 6) vs. § 17b FStrG (Abs. 4 cites § 74b VwVfG while Abs. 7 still cites § 74 Absatz 7 VwVfG)](docs/images/bug_fstrg_17b_vs_vwvfg_74.jpg)

- **Lean 4 proof:** `bug_fstrg_17b_cites_nonexistent_vwvfg_74_abs7`

### Additional Confirmed Live Bugs (Full Details in [`reports/confirmed_bugs.md`](reports/confirmed_bugs.md))
- **July/Oct 2026 `VwVfG § 73` Cascade:** `BBergG § 57e Abs. 8`, `EnWG § 43a`/`§ 43d`, `LuftVG § 10`, and `MBPlG § 2` still cite removed `VwVfG § 73 Abs. 6, 8, 9` (`VwVfG § 73` now ends at Abs. 4).
- **Phantom AML Authority in the Fiscal Code:** `AO § 31b Abs. 3a` mandates transmitting taxpayer data to a state authority under `GwG § 50c` — which does not exist (`GwG 2017` itself records an unexecutable Dec 2024 amendment *"da § 50c nicht vorhanden ist"*).
- **Care-Reform Orphan:** `BBhV § 38f` & `§ 39b` cite repealed `SGB XI § 38a` (relocated to `§§ 45f–45h SGB XI`).
- **Staggered Effective-Date Mismatch:** `ALG § 36` & `AufAG § 1` already cite `SGB V § 44c` (*Teilarbeitsunfähigkeit*), which does not enter into force until **1 Jan 2028**.
- **Dead Triggers, Delegations & Off-by-One Refs:** `EnSiG § 30` → repealed `EnWG §§ 50a–50d`; `BAFinBefugV § 1` → repealed `WpHG § 102`; `BeitrVV § 2 Abs. 3` → repealed `SGB IV § 134`; `ÜSchuldStatG § 5 Abs. 2 Nr. 3` → nonexistent `SGB XII § 11 Abs. 5 Satz 2` (debt counseling is in Abs. 4 Satz 2); `AO § 180` → repealed `BewG § 118`; `AVBFernwärmeV § 34` → `HGB § 4` (repealed 1998); `BLG § 34` → repealed `BGB § 225` + semantic shift on `BGB § 209` (2002).
- **28 officially unexecutable amendments** (`"nicht ausführbar"`) and **1 XML enactment/amendment date inversion** (`AMVerkRV`).

### Broken Criminal & Administrative-Fine Provisions (`brokenSanctionRef`, Art. 103 Abs. 2 GG)

The Lean 4 verifier automatically classifies norms by `SanctionKind` (*Strafvorschrift* / *Bußgeldvorschrift*) and elevates broken predicate references into a dedicated high-priority fault class (`brokenSanctionRef`). Confirmed live fine provisions proved in [`GermanLaw/ConfirmedFaults.lean`](GermanLaw/ConfirmedFaults.lean) (**22 theorems total**, zero `sorry`):

- **[`PAngV 2022 § 20 Nr. 1`](https://www.gesetze-im-internet.de/pangv_2022/__20.html) → repealed [`PAngV § 18`](https://www.gesetze-im-internet.de/pangv_2022/__18.html)** (repealed 19 Oct 2026, `BGBl. 2026 I Nr. 314`, while § 20 still fines violations *"entgegen § 18"*; `sanction_pangv_20_cites_repealed_18`)
- **[`KSpG § 43 Abs. 1 Nr. 16d`](https://www.gesetze-im-internet.de/kspg/__43.html) → nonexistent [`KSpG § 33 Abs. 5 Satz 1`](https://www.gesetze-im-internet.de/kspg/__33.html)** (`§ 33 KSpG` only has paragraphs (1)–(4); `sanction_kspg_43_cites_nonexistent_33_abs5`)
- **[`WpHG § 120 Abs. 8 Nr. 122`](https://www.gesetze-im-internet.de/wphg/__120.html) → nonexistent [`WpHG § 82 Abs. 11`](https://www.gesetze-im-internet.de/wphg/__82.html)** (`§ 82 WpHG` ends at (9); `sanction_wphg_120_cites_nonexistent_82_abs11`)
- **[`BMG § 54 Abs. 2 Nr. 5`](https://www.gesetze-im-internet.de/bmg/__54.html) → nonexistent [`BMG § 28 Abs. 4`](https://www.gesetze-im-internet.de/bmg/__28.html)** (`§ 28 BMG` only has paragraphs (1)–(3); `sanction_bmg_54_cites_nonexistent_28_abs4`)
- **[`EnWG § 95 Abs. 1 Nr. 4c & 5d`](https://www.gesetze-im-internet.de/enwg_2005/__95.html) → nonexistent [`EnWG § 35h Abs. 7`](https://www.gesetze-im-internet.de/enwg_2005/__35h.html)** (live duty in [`§ 35j Abs. 7`](https://www.gesetze-im-internet.de/enwg_2005/__35j.html)) & **repealed [`EnWG § 50f`](https://www.gesetze-im-internet.de/enwg_2005/__50f.html)** (`sanction_enwg_95_cites_nonexistent_35h_abs7`, `sanction_enwg_95_cites_repealed_50f`)
- **[`BörsG § 50 Abs. 1 Nr. 22`](https://www.gesetze-im-internet.de/b_rsg_2007/__50.html) → repealed [`BörsG § 26e Satz 1`](https://www.gesetze-im-internet.de/b_rsg_2007/__26e.html)** (`sanction_boersg_50_cites_repealed_26e`)

---

## Independent Cross-Checking & Reporting

1. **Consolidated federal text:** Check the direct `gesetze-im-internet.de` links above.
2. **Official Federal Law Gazette & Errata (`recht.bund.de`):** Inspect [BGBl. 2026 I Nr. 304](https://www.recht.bund.de/bgbl/1/2026/304/VO.html), [Nr. 224](https://www.recht.bund.de/bgbl/1/2026/224/VO.html), and [Nr. 199](https://www.recht.bund.de/bgbl/1/2026/199/VO.html). Search `Berichtigung` with `Bundesgesetzblatt → Teil I` and `Jahr der Verkündung → 2026` to confirm no subsequent erratum has been published.
3. **Pending Bundestag bills:** Search [`dip.bundestag.de`](https://dip.bundestag.de/) (21st electoral term) for `"120a" BBergG`, `"99b" WHG`, or `"17b" FStrG`.
4. **Scheduled future versions:** Check [`buzer.de`](https://www.buzer.de/) for enacted future amendments (*künftige Fassungen*).
5. **Where to report:** Send concise citations (including BGBl number & page) to the lead federal ministry (BMWE/BMUKN for `BBergG`/`BImSchG`/`WHG`; BMV/BMI for `FStrG`/`VwVfG`; BMF for `AO`/`GwG`) and/or the Federal Ministry of Justice (`poststelle@bmj.bund.de`, *Rechtsförmlichkeit & Rechtsbereinigung*).

---

## Full-Corpus Audit Results & Quick Start

- **6,153 / 6,153** federal statutes verified (0 parse errors); **4,309 / 6,153 (70.0%)** pass with zero findings (including live Grundgesetz proofs in [`GermanLaw/Proofs.lean`](GermanLaw/Proofs.lean)).
- Full reports: [`reports/structural_audit.md`](reports/structural_audit.md) and [`reports/structural_audit.json`](reports/structural_audit.json).

```powershell
# Build Lean 4 library, verifier, 42 compiled statutes, GG proofs, and all 22 bug-witness theorems
lake build

# Run Python unit tests
uv run --with pytest pytest -v

# End-to-end on the 20 core federal codes
python -m pipeline.cli run --preset core

# Full federal corpus (all ~6,153 statutes) via Lean 4 JSON-corpus mode
python -m pipeline.cli run --all --workers 6 --skip-codegen
```

---

## Related Projects & Ecosystem

`lean-german-law` complements several open-source initiatives around *Law as Code*, formal verification, and machine-readable German law:

- **[`lexifina/germany-law`](https://github.com/lexifina/germany-law):** Large historical multi-level Git archive (federal, 16 Länder, courts, municipalities) with Python vulnerability detectors for lapsed deadlines, obsolete currencies, and dead fines (not yet formalized in Lean; complementary to our cross-statute Lean 4 structural audit).
- **[`cool-japan/legalis`](https://github.com/cool-japan/legalis) (*Legalis-RS*):** Rust framework with optional Z3 SMT verification for legal simulation, including a German jurisdiction module (`jurisdictions/de/` covering fragments of BGB, GmbHG, HGB, and GG).
- **[`CatalaLang/catala`](https://github.com/CatalaLang/catala):** Literate *Rules as Code* programming language (Inria) for tax and social-benefit legislation with formal verification backends.
- **[`jhhuh/deontic`](https://github.com/jhhuh/deontic):** Experimental formalization of small BGB fragments in Agda using deontic logic.
- **[`digitalservicebund`](https://github.com/digitalservicebund) (DigitalService of the Federal Government) & [`bundestag/gesetze`](https://github.com/bundestag/gesetze):** Open federal GovTech infrastructure (Digitalcheck, LegalDocML.de / eNorm) and version-controlled Git mirror of German federal statutes.
- **[`Klotzkette/claude-fuer-deutsches-recht`](https://github.com/Klotzkette/claude-fuer-deutsches-recht):** German legal-AI skill collection emphasizing source hygiene against `gesetze-im-internet.de`.

---

## License
Licensed under the [MIT License](LICENSE). Official German federal statutes are public-domain official works under § 5(1) UrhG. Not legal advice.
