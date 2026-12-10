import GermanLaw.Types
import GermanLaw.Verify
import GermanLaw.Statutes.Ao1977
import GermanLaw.Statutes.AvbfernwRmev
import GermanLaw.Statutes.BRsg2007
import GermanLaw.Statutes.Bafinbefugv
import GermanLaw.Statutes.Bbergg
import GermanLaw.Statutes.Bbhv
import GermanLaw.Statutes.Beitrvv
import GermanLaw.Statutes.Bewg
import GermanLaw.Statutes.Bgb
import GermanLaw.Statutes.Bimschg
import GermanLaw.Statutes.Blg
import GermanLaw.Statutes.Bmg
import GermanLaw.Statutes.Ensig1975
import GermanLaw.Statutes.Enwg2005
import GermanLaw.Statutes.Fstrg
import GermanLaw.Statutes.Gwg2017
import GermanLaw.Statutes.Hgb
import GermanLaw.Statutes.Kspg
import GermanLaw.Statutes.Pangv2022
import GermanLaw.Statutes.Schuldstatg
import GermanLaw.Statutes.Sgb11
import GermanLaw.Statutes.Sgb12
import GermanLaw.Statutes.Sgb4
import GermanLaw.Statutes.Vwvfg
import GermanLaw.Statutes.Whg2009
import GermanLaw.Statutes.Wphg

/-
  GermanLaw.ConfirmedFaults
  Machine-checked Lean 4 witnesses proving confirmed genuine structural bugs
  in live consolidated German federal statutes (gesetze-im-internet.de, Dec 2026).

  Each theorem verifies a specific real-world statutory defect directly against
  the compiled Lean 4 representations of the official federal XML statutes.
-/

namespace GermanLaw.ConfirmedFaults

open GermanLaw.Statutes

/-- Helper predicate: check whether verifying `pair` yields a fault matching
    `(kind, srcStatute, srcNorm, target)`. -/
def hasFault
    (statutes : Array Statute)
    (kind : FaultKind)
    (srcStatute : String)
    (srcNorm : String)
    (target : String) : Bool :=
  (verifyCorpus statutes).faults.any fun f =>
    f.kind == kind &&
    f.statute == srcStatute &&
    f.sourceNorm == some srcNorm &&
    f.target == some target

/-- Bug #1a (Oct 2026 off-by-one drafting error, BGBl. 2026 I Nr. 304, S. 40):
    BBergG § 120a Abs. 2 cites "§ 65 Absatz 3 BImSchG", but BImSchG § 65
    (inserted by Art. 1, S. 16 of the exact same Act) only has paragraphs (1) and (2). -/
theorem bug_bbergg_120a_cites_nonexistent_bimschg_65_abs3 :
    hasFault #[Bbergg.statute, Bimschg.statute]
      .absatzOutOfBounds "BBergG" "§ 120a" "BImSchG § 65 Abs. 3" = true := by
  native_decide

/-- Bug #1b (Twin off-by-one drafting error in the exact same Act, BGBl. 2026 I Nr. 304, S. 26):
    WHG § 99b Abs. 2 explicitly states "Für die Verjährung ... ist § 65 Absatz 3 BImSchG
    entsprechend anzuwenden", but BImSchG § 65 only has paragraphs (1) and (2). -/
theorem bug_whg_99b_cites_nonexistent_bimschg_65_abs3 :
    hasFault #[Whg2009.statute, Bimschg.statute]
      .absatzOutOfBounds "WHG 2009" "§ 99b" "BImSchG § 65 Abs. 3" = true := by
  native_decide

/-- Bug #2 (July 2026 VwVfG reform partial update inside the same section):
    FStrG § 17b Abs. 4 was updated to cite § 74b VwVfG, while Abs. 7 of the
    same section still cites the removed § 74 Abs. 7 VwVfG (VwVfG § 74 now ends at Abs. 6). -/
theorem bug_fstrg_17b_cites_nonexistent_vwvfg_74_abs7 :
    hasFault #[Fstrg.statute, Vwvfg.statute]
      .absatzOutOfBounds "FStrG" "§ 17b" "VwVfG § 74 Abs. 7" = true := by
  native_decide

/-- Bug #3a (July/Oct 2026 VwVfG § 73 reform cascade):
    BBergG § 57e Abs. 8 (amended Oct 13, 2026) still cites § 73 Abs. 6 VwVfG,
    which was removed when VwVfG § 73 was shortened to paragraphs (1)–(4). -/
theorem bug_bbergg_57e_cites_nonexistent_vwvfg_73_abs6 :
    hasFault #[Bbergg.statute, Vwvfg.statute]
      .absatzOutOfBounds "BBergG" "§ 57e" "VwVfG § 73 Abs. 6" = true := by
  native_decide

/-- Bug #3b (July 2026 VwVfG § 73 reform cascade):
    EnWG § 43a still cites both § 73 Abs. 6 and § 73 Abs. 9 VwVfG (max Abs. is 4). -/
theorem bug_enwg_43a_cites_nonexistent_vwvfg_73_abs6_and_9 :
    hasFault #[Enwg2005.statute, Vwvfg.statute]
      .absatzOutOfBounds "EnWG 2005" "§ 43a" "VwVfG § 73 Abs. 6" &&
    hasFault #[Enwg2005.statute, Vwvfg.statute]
      .absatzOutOfBounds "EnWG 2005" "§ 43a" "VwVfG § 73 Abs. 9" = true := by
  native_decide

/-- Bug #4 (Phantom authority in Germany's core Fiscal Code):
    AO § 31b Abs. 3a mandates transmitting taxpayer data to a "Koordinierende Stelle
    nach § 50c des Geldwäschegesetzes", but § 50c GwG does not exist. -/
theorem bug_ao_31b_cites_nonexistent_gwg_50c :
    hasFault #[Ao1977.statute, Gwg2017.statute]
      .danglingExternalRef "AO 1977" "§ 31b" "GwG 2017 § 50c" = true := by
  native_decide

/-- Companion to Bug #4: GwG 2017 itself records an unexecutable 2024 amendment
    because § 50c does not exist. -/
theorem bug_gwg_2017_has_unexecutable_amendment :
    hasExecutableAmendments Gwg2017.statute = false := by
  native_decide

/-- Bug #5 (Care reform orphan in Federal Civil Service Healthcare Ordinance):
    BBhV § 38f grants benefits under § 38a Abs. 1 SGB XI, which was repealed and
    relocated to §§ 45f–45h SGB XI. -/
theorem bug_bbhv_38f_cites_missing_sgb11_38a :
    hasFault #[Bbhv.statute, Sgb11.statute]
      .danglingExternalRef "BBhV" "§ 38f" "SGB 11 § 38a" = true := by
  native_decide

/-- Bug #6 (Dead energy-crisis trigger):
    EnSiG § 30 Abs. 2 defines an imminent energy crisis using power-plant callups
    under EnWG §§ 50a–50d, which are repealed ((weggefallen)). -/
theorem bug_ensig_30_cites_repealed_enwg_50a :
    hasFault #[Ensig1975.statute, Enwg2005.statute]
      .refToRepealedNorm "EnSiG 1975" "§ 30" "EnWG 2005 § 50a" = true := by
  native_decide

/-- Bug #7 (BaFin rulemaking delegation pointing to repealed WpHG norm):
    BAFinBefugV § 1 Nr. 1 authorizes regulations under WpHG § 102 Abs. 1 Satz 3,
    which is repealed ((weggefallen)). -/
theorem bug_bafinbefugv_1_cites_repealed_wphg_102 :
    hasFault #[Bafinbefugv.statute, Wphg.statute]
      .refToRepealedNorm "BAFinBefugV" "§ 1" "WpHG § 102" = true := by
  native_decide

/-- Bug #8 (Social security contribution formula pointing to repealed SGB IV norm):
    BeitrVV § 2 Abs. 3 prescribes contribution calculations for SGB IV § 134,
    which is repealed ((weggefallen)). -/
theorem bug_beitrvv_2_cites_repealed_sgb4_134 :
    hasFault #[Beitrvv.statute, Sgb4.statute]
      .refToRepealedNorm "BeitrVV" "§ 2" "SGB 4 § 134" = true := by
  native_decide

/-- Bug #9 (Off-by-one paragraph reference in Over-Indebtedness Statistics Act):
    ÜSchuldStatG § 5 Abs. 2 Nr. 3 cites SGB XII § 11 Abs. 5 Satz 2, whereas
    SGB XII § 11 only has paragraphs (1)–(4) (debt counseling is in Abs. 4 Satz 2). -/
theorem bug_ueschuldstatg_5_cites_nonexistent_sgb12_11_abs5 :
    hasFault #[Schuldstatg.statute, Sgb12.statute]
      .absatzOutOfBounds "ÜSchuldStatG" "§ 5" "SGB 12 § 11 Abs. 5" = true := by
  native_decide

/-- Bug #10a (Tax Code citing repealed wealth-tax valuation norm):
    AO § 180 Abs. 1 Nr. 3 still cites BewG § 118, repealed inside (XXXX) §§ 110 bis 120. -/
theorem bug_ao_180_cites_repealed_bewg_118 :
    hasFault #[Ao1977.statute, Bewg.statute]
      .refToRepealedNorm "AO 1977" "§ 180" "BewG § 118" = true := by
  native_decide

/-- Bug #10b (District Heating Ordinance citing HGB § 4, repealed in 1998):
    AVBFernwärmeV § 34 Abs. 1 still defines court jurisdiction using repealed HGB § 4. -/
theorem bug_avbfernwaermev_34_cites_repealed_hgb_4 :
    hasFault #[AvbfernwRmev.statute, Hgb.statute]
      .refToRepealedNorm "AVBFernwärmeV" "§ 34" "HGB § 4" = true := by
  native_decide

/-- Bug #10c (Federal Requisitioning Act citing BGB §§ 202–225, repealed in 2002):
    BLG § 34 Abs. 1 cites repealed BGB § 225 (and cites BGB § 209 for Klageerhebung,
    whose meaning shifted in the 2002 Schuldrechtsreform). -/
theorem bug_blg_34_cites_repealed_bgb_225 :
    hasFault #[Blg.statute, Bgb.statute]
      .refToRepealedNorm "BLG" "§ 34" "BGB § 225" = true := by
  native_decide

-- ============================================================================
-- Confirmed Broken Sanction Norms (Bußgeldvorschriften, Art. 103 Abs. 2 GG)
-- ============================================================================

/-- Sanction Bug #1 (Oct 2026 Price Indication Ordinance, Art. 3 G v. 19.10.2026 I Nr. 314):
    PAngV 2022 § 20 Nr. 1 fines violations of § 18 PAngV, which is repealed ((weggefallen)). -/
theorem sanction_pangv_20_cites_repealed_18 :
    hasFault #[Pangv2022.statute]
      .brokenSanctionRef "PAngV 2022" "§ 20" "PAngV 2022 § 18" = true := by
  native_decide

/-- Sanction Bug #2 (Carbon Storage Act, amended Nov 2025):
    KSpG § 43 Abs. 1 Nr. 16d fines violations of § 33 Abs. 5 Satz 1 KSpG,
    but KSpG § 33 only has paragraphs (1)–(4). -/
theorem sanction_kspg_43_cites_nonexistent_33_abs5 :
    hasFault #[Kspg.statute]
      .brokenSanctionRef "KSpG" "§ 43" "KSpG § 33 Abs. 5" = true := by
  native_decide

/-- Sanction Bug #3 (Securities Trading Act, amended May 2026):
    WpHG § 120 Abs. 8 Nr. 122 fines violations of § 82 Abs. 11 WpHG,
    but WpHG § 82 only has numbered paragraphs up to (9). -/
theorem sanction_wphg_120_cites_nonexistent_82_abs11 :
    hasFault #[Wphg.statute]
      .brokenSanctionRef "WpHG" "§ 120" "WpHG § 82 Abs. 11" = true := by
  native_decide

/-- Sanction Bug #4 (Federal Registration Act, amended Jul 2026):
    BMG § 54 Abs. 2 Nr. 5 fines violations of orders under § 28 Abs. 4 BMG,
    but BMG § 28 only has paragraphs (1)–(3). -/
theorem sanction_bmg_54_cites_nonexistent_28_abs4 :
    hasFault #[Bmg.statute]
      .brokenSanctionRef "BMG" "§ 54" "BMG § 28 Abs. 4" = true := by
  native_decide

/-- Sanction Bug #5a (Energy Industry Act, amended Nov 2026):
    EnWG § 95 Abs. 1 Nr. 4c fines gas-storage conversions without approval under
    § 35h Abs. 7 Satz 1 EnWG, but EnWG § 35h only has paragraphs (1)–(3). -/
theorem sanction_enwg_95_cites_nonexistent_35h_abs7 :
    hasFault #[Enwg2005.statute]
      .brokenSanctionRef "EnWG 2005" "§ 95" "EnWG 2005 § 35h Abs. 7" = true := by
  native_decide

/-- Sanction Bug #5b (Energy Industry Act, amended Nov 2026):
    EnWG § 95 Abs. 1 Nr. 5 Buchst. d fines violations of repealed § 50f Abs. 1 EnWG. -/
theorem sanction_enwg_95_cites_repealed_50f :
    hasFault #[Enwg2005.statute]
      .brokenSanctionRef "EnWG 2005" "§ 95" "EnWG 2005 § 50f" = true := by
  native_decide

/-- Sanction Bug #6 (Stock Exchange Act, amended Feb 2026):
    BörsG § 50 Abs. 1 Nr. 22 fines exchange operators for violating § 26e Satz 1 BörsG,
    which is repealed ((weggefallen)). -/
theorem sanction_boersg_50_cites_repealed_26e :
    hasFault #[BRsg2007.statute]
      .brokenSanctionRef "BörsG 2007" "§ 50" "BörsG 2007 § 26e" = true := by
  native_decide

end GermanLaw.ConfirmedFaults
