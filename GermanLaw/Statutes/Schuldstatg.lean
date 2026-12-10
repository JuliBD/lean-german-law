import GermanLaw.Types

/-
  Auto-generated Lean 4 representation of: ÜSchuldStatG
  Title     : Gesetz über die Statistik der Überschuldung privater Personen
  DokNr     : BJNR308300011
  BuildDate : 20261203215514
  Norms     : 10 | Hierarchy: 0
-/

namespace GermanLaw.Statutes.Schuldstatg

private def norms_0 : Array Norm := #[
  { doknr := "BJNR308300011BJNE000100001", designator := { kind := .paragraph, label := "1", raw := "§ 1" }, title := "Art und Zweck", status := .inForce },
  { doknr := "BJNR308300011BJNE000200001", designator := { kind := .paragraph, label := "2", raw := "§ 2" }, title := "Durchführung", status := .inForce },
  { doknr := "BJNR308300011BJNE000300001", designator := { kind := .paragraph, label := "3", raw := "§ 3" }, title := "Erhebungseinheiten", status := .inForce, refs := #[{ rawText := "§ 305 Absatz 1 Nummer 1 der Insolvenzordnung", scope := .external, targetStatute := "InsO", targetKey := { kind := .paragraph, label := "305" }, absatz := (some 1) }] },
  { doknr := "BJNR308300011BJNE000400001", designator := { kind := .paragraph, label := "4", raw := "§ 4" }, title := "Periodizität", status := .inForce },
  { doknr := "BJNR308300011BJNE000501125", designator := { kind := .paragraph, label := "5", raw := "§ 5" }, title := "Erhebungsmerkmale, Berichtszeitpunkte und -zeiträume", status := .inForce, absatzCount := 2, maxAbsatz := 2, refs := #[{ rawText := "§ 3 Nummer 1 bis 3", scope := .internal, targetStatute := "ÜSchuldStatG", targetKey := { kind := .paragraph, label := "3" } }, { rawText := "§ 305 Absatz 1 Nummer 1 der Insolvenzordnung", scope := .external, targetStatute := "InsO", targetKey := { kind := .paragraph, label := "305" }, absatz := (some 1) }, { rawText := "§ 3 Nummer 4", scope := .internal, targetStatute := "ÜSchuldStatG", targetKey := { kind := .paragraph, label := "3" } }, { rawText := "§ 3 Nummer 4", scope := .internal, targetStatute := "ÜSchuldStatG", targetKey := { kind := .paragraph, label := "3" } }, { rawText := "§ 3 Nummer 4", scope := .internal, targetStatute := "ÜSchuldStatG", targetKey := { kind := .paragraph, label := "3" } }, { rawText := "§ 16a Nummer 2 des Zweiten Buches Sozialgesetzbuch", scope := .external, targetStatute := "SGB 2", targetKey := { kind := .paragraph, label := "16a" } }, { rawText := "§ 11 Absatz 5 Satz 2 des Zwölften Buches Sozialgesetzbuch", scope := .external, targetStatute := "SGB 12", targetKey := { kind := .paragraph, label := "11" }, absatz := (some 5), satz := (some 2) }, { rawText := "§ 305 Absatz 1 Nummer 1 der Insolvenzordnung", scope := .external, targetStatute := "InsO", targetKey := { kind := .paragraph, label := "305" }, absatz := (some 1) }, { rawText := "§ 903 Absatz 1 Satz 2 der Zivilprozessordnung", scope := .external, targetStatute := "ZPO", targetKey := { kind := .paragraph, label := "903" }, absatz := (some 1), satz := (some 2) }] },
  { doknr := "BJNR308300011BJNE000700000", designator := { kind := .paragraph, label := "6", raw := "§ 6" }, title := "Hilfsmerkmale", status := .inForce, refs := #[{ rawText := "§ 3 Nummer 4", scope := .internal, targetStatute := "ÜSchuldStatG", targetKey := { kind := .paragraph, label := "3" } }, { rawText := "§ 3 Nummer 4", scope := .internal, targetStatute := "ÜSchuldStatG", targetKey := { kind := .paragraph, label := "3" } }] },
  { doknr := "BJNR308300011BJNE000800000", designator := { kind := .paragraph, label := "7", raw := "§ 7" }, title := "Auskunftserteilung", status := .inForce, absatzCount := 3, maxAbsatz := 3, refs := #[{ rawText := "§§ 5 und 6", scope := .internal, targetStatute := "ÜSchuldStatG", targetKey := { kind := .paragraph, label := "5" } }, { rawText := "§§ 5 und 6", scope := .internal, targetStatute := "ÜSchuldStatG", targetKey := { kind := .paragraph, label := "6" } }] },
  { doknr := "BJNR308300011BJNE000900000", designator := { kind := .paragraph, label := "8", raw := "§ 8" }, title := "Übermittlung von Tabellen und Einzelangaben an oberste Bundes- oder Landesbehörden oder an Statistikstellen der Gemeinden oder Gemeindeverbände", status := .inForce, absatzCount := 2, maxAbsatz := 2 },
  { doknr := "BJNR308300011BJNE001000000", designator := { kind := .paragraph, label := "9", raw := "§ 9" }, title := "Bericht", status := .inForce },
  { doknr := "BJNR308300011BJNE001100000", designator := { kind := .paragraph, label := "10", raw := "§ 10" }, title := "Inkrafttreten", status := .inForce }
]

private def standangabenData : Array AmendmentEvent := #[
  { standtyp := "Stand", kommentar := "Geändert durch Art. 3 Abs. 3 G v. 22.11.2020 I 2466", date := (some { year := 2020, month := 11, day := 22 }), bgblRef := (some "I 2466") }
]

def statute : Statute := {
  slug := "_schuldstatg"
  doknr := "BJNR308300011"
  jurabk := "ÜSchuldStatG"
  amtabk := "ÜSchuldStatG"
  langue := "Gesetz über die Statistik der Überschuldung privater Personen"
  buildDate := "20261203215514"
  ausfertigungDatum := (some { year := 2011, month := 12, day := 22 })
  fundstelle := "BGBl I 2011, 3083"
  standangaben := standangabenData
  hierarchy := #[]
  norms := norms_0
}

end GermanLaw.Statutes.Schuldstatg
