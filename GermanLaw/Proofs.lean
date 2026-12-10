import GermanLaw.Types
import GermanLaw.Verify
import GermanLaw.Statutes.Gg

/-
  GermanLaw.Proofs
  Kernel-checked Lean 4 soundness tests & invariants for the structural verifier.
  Additional statute-level theorems are generated alongside compiled statutes
  in `GermanLaw/Statutes/`.
-/

namespace GermanLaw.Proofs

/-- Sample synthetic valid statute demonstrating kernel-checked verification. -/
def sampleValidStatute : Statute := {
  slug := "beispielg"
  doknr := "BJNR000000001"
  jurabk := "BeispielG"
  amtabk := "BeispielG"
  langue := "Beispielgesetz für die formale Prüfung"
  ausfertigungDatum := some { year := 2024, month := 1, day := 1 }
  standangaben := #[
    { standtyp := "Stand"
      kommentar := "Zuletzt geändert durch Art. 1 G v. 1.6.2025 I Nr. 10"
      date := some { year := 2025, month := 6, day := 1 } }
  ]
  hierarchy := #[
    { kennzahl := "010", bez := "Abschnitt 1", titel := "Allgemeines" },
    { kennzahl := "010010", bez := "Titel 1", titel := "Grundsatz" }
  ]
  norms := #[
    { doknr := "BJNR000000001BJNE0001"
      designator := { kind := .paragraph, label := "1", raw := "§ 1" }
      title := "Anwendungsbereich"
      status := .inForce
      gliederungKennzahl := some "010010"
      absatzCount := 2
      maxAbsatz := 2
      refs := #[
        { rawText := "§ 2 Abs. 1"
          scope := .internal
          targetStatute := "BeispielG"
          targetKey := { kind := .paragraph, label := "2" }
          absatz := some 1 }
      ] },
    { doknr := "BJNR000000001BJNE0002"
      designator := { kind := .paragraph, label := "2", raw := "§ 2" }
      title := "Begriffsbestimmungen"
      status := .inForce
      gliederungKennzahl := some "010010"
      absatzCount := 1
      maxAbsatz := 1 }
  ]
}

/-- Sample statute with a live citation pointing to a repealed paragraph inside (XXXX) §§ 3 bis 5. -/
def sampleBrokenStatute : Statute := {
  slug := "defektg"
  doknr := "BJNR000000002"
  jurabk := "DefektG"
  langue := "Gesetz mit Verweis auf weggefallene Norm"
  ausfertigungDatum := some { year := 2020, month := 5, day := 10 }
  hierarchy := #[
    { kennzahl := "010", bez := "Abschnitt 1", titel := "Regeln" }
  ]
  norms := #[
    { doknr := "BJNR000000002BJNE0001"
      designator := { kind := .paragraph, label := "1", raw := "§ 1" }
      title := "Verweisung"
      status := .inForce
      gliederungKennzahl := some "010"
      absatzCount := 1
      maxAbsatz := 1
      refs := #[
        { rawText := "§ 4"
          scope := .internal
          targetStatute := "DefektG"
          targetKey := { kind := .paragraph, label := "4" } }
      ] },
    { doknr := "BJNR000000002BJNE0002"
      designator := { kind := .repealedRange, label := "3-5", raw := "(XXXX) §§ 3 bis 5" }
      title := "(weggefallen)"
      status := .repealed
      gliederungKennzahl := some "010"
      repealedMembers := #[
        { kind := .paragraph, label := "3" },
        { kind := .paragraph, label := "4" },
        { kind := .paragraph, label := "5" }
      ] }
  ]
}

theorem sampleValid_hierarchy_ok :
    hasValidHierarchy sampleValidStatute = true := by
  native_decide

theorem sampleValid_unique_norms :
    hasUniqueNorms sampleValidStatute = true := by
  native_decide

theorem sampleValid_zero_faults :
    (verifyCorpus #[sampleValidStatute]).faults.isEmpty = true := by
  native_decide

theorem sampleBroken_detects_repealed_ref :
    ((verifyCorpus #[sampleBrokenStatute]).faults.any (fun f => f.kind == .refToRepealedNorm)) = true := by
  native_decide

/-- Synthetic Bußgeldvorschrift citing a repealed predicate norm must emit brokenSanctionRef. -/
def sampleBrokenSanctionStatute : Statute := {
  slug := "bussgeldtestg"
  doknr := "BJNR000000003"
  jurabk := "BussgeldTestG"
  langue := "Gesetz mit defekter Bußgeldvorschrift"
  ausfertigungDatum := some { year := 2022, month := 1, day := 1 }
  norms := #[
    { doknr := "BJNR000000003BJNE0001"
      designator := { kind := .paragraph, label := "1", raw := "§ 1" }
      title := "(weggefallen)"
      status := .repealed },
    { doknr := "BJNR000000003BJNE0002"
      designator := { kind := .paragraph, label := "2", raw := "§ 2" }
      title := "Bußgeldvorschriften"
      status := .inForce
      sanctionKind := .administrativeFine
      refs := #[
        { rawText := "§ 1"
          scope := .internal
          targetStatute := "BussgeldTestG"
          targetKey := { kind := .paragraph, label := "1" } }
      ] }
  ]
}

theorem sampleBrokenSanction_detects_brokenSanctionRef :
    ((verifyCorpus #[sampleBrokenSanctionStatute]).faults.any (fun f => f.kind == .brokenSanctionRef)) = true := by
  native_decide

/-- Strict chronological order on statutory dates is irreflexive. -/
theorem date_lt_irrefl (d : Date) : ¬ (d < d) := by
  change ¬ (d.year < d.year ∨ (d.year = d.year ∧ d.month < d.month) ∨
    (d.year = d.year ∧ d.month = d.month ∧ d.day < d.day))
  omega

/-- Strict chronological order on statutory dates is transitive. -/
theorem date_lt_trans {a b c : Date} (hab : a < b) (hbc : b < c) : a < c := by
  change a.year < b.year ∨ (a.year = b.year ∧ a.month < b.month) ∨
    (a.year = b.year ∧ a.month = b.month ∧ a.day < b.day) at hab
  change b.year < c.year ∨ (b.year = c.year ∧ b.month < c.month) ∨
    (b.year = c.year ∧ b.month = c.month ∧ b.day < c.day) at hbc
  change a.year < c.year ∨ (a.year = c.year ∧ a.month < c.month) ∨
    (a.year = c.year ∧ a.month = c.month ∧ a.day < c.day)
  omega

/-- Top-level Gliederungskennzahl (<= 3 digits) has no parent. -/
theorem top_level_has_no_parent (h : HierarchyNode) (hlen : h.kennzahl.length ≤ 3) :
    h.parentKennzahl = none := by
  unfold HierarchyNode.parentKennzahl
  simp [hlen]

/-- Live Grundgesetz (GG) formal structural proofs checked by Lean 4. -/
theorem gg_has_valid_hierarchy :
    hasValidHierarchy GermanLaw.Statutes.Gg.statute = true := by
  native_decide

theorem gg_has_unique_norms :
    hasUniqueNorms GermanLaw.Statutes.Gg.statute = true := by
  native_decide

theorem gg_has_executable_amendments :
    hasExecutableAmendments GermanLaw.Statutes.Gg.statute = true := by
  native_decide

end GermanLaw.Proofs
