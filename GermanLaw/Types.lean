/-
  GermanLaw.Types
  Structural Ontology for German Federal Law (Bundesrecht)
  modeled after gesetze-im-internet.de (gii-norm.dtd).
-/

namespace GermanLaw

/-- Calendar date (YYYY-MM-DD) for enactment and amendment chronology. -/
structure Date where
  year  : Nat
  month : Nat
  day   : Nat
  deriving Repr, DecidableEq, BEq, Inhabited, Ord

instance : LT Date where
  lt a b :=
    a.year < b.year ∨
    (a.year = b.year ∧ a.month < b.month) ∨
    (a.year = b.year ∧ a.month = b.month ∧ a.day < b.day)

instance : DecidableRel (· < · : Date → Date → Prop) := fun a b => by
  unfold LT.lt instLTDate
  infer_instance

instance : ToString Date where
  toString d :=
    let pad2 (n : Nat) := if n < 10 then s!"0{n}" else toString n
    let pad4 (n : Nat) :=
      if n < 10 then s!"000{n}"
      else if n < 100 then s!"00{n}"
      else if n < 1000 then s!"0{n}"
      else toString n
    s!"{pad4 d.year}-{pad2 d.month}-{pad2 d.day}"

/-- Whether a statutory provision is numbered with §, Art., Anlage, or special front/back matter. -/
inductive NormKind where
  | paragraph    -- § 1, § 312g
  | article      -- Art 1, Art 20a
  | annex        -- Anlage, Anlage 1
  | toc          -- Inhaltsübersicht
  | preamble     -- Präambel, Eingangsformel, Schlussformel
  | repealedRange -- (XXXX) §§ 3 bis 6
  | other
  deriving Repr, DecidableEq, BEq, Inhabited, Hashable

instance : ToString NormKind where
  toString
    | .paragraph     => "§"
    | .article       => "Art."
    | .annex         => "Anlage"
    | .toc           => "Inhaltsübersicht"
    | .preamble      => "Vorspruch"
    | .repealedRange => "(XXXX)"
    | .other         => "Sonst"

/-- Canonical norm designator within a statute, e.g. ("§", "312g") or ("Art", "20a"). -/
structure NormDesignator where
  kind  : NormKind
  label : String -- canonical normalized label, e.g. "312g", "20", "1"
  raw   : String -- original <enbez> string from XML, e.g. "§ 312g", "Art 20"
  deriving Repr, DecidableEq, BEq, Inhabited, Hashable

/-- Canonical key ignoring `raw` formatting differences (e.g., "Art. 20" vs "Art 20"). -/
structure NormKey where
  kind  : NormKind
  label : String
  deriving Repr, DecidableEq, BEq, Inhabited, Hashable

def NormDesignator.key (d : NormDesignator) : NormKey :=
  { kind := d.kind, label := d.label }

instance : ToString NormKey where
  toString k :=
    match k.kind with
    | .paragraph => s!"§ {k.label}"
    | .article   => s!"Art. {k.label}"
    | .annex     => if k.label.isEmpty then "Anlage" else s!"Anlage {k.label}"
    | _          => k.label

instance : ToString NormDesignator where
  toString d := if d.raw.isEmpty then toString d.key else d.raw

/-- Lifecycle status of a statutory norm. -/
inductive NormStatus where
  | inForce
  | repealed    -- (weggefallen), (aufgehoben), "-"
  | placeholder -- (unbesetzt)
  deriving Repr, DecidableEq, BEq, Inhabited

instance : ToString NormStatus where
  toString
    | .inForce     => "inForce"
    | .repealed    => "repealed"
    | .placeholder => "placeholder"

/-- Hierarchy node (<gliederungseinheit>), e.g. Buch 1 -> Abschnitt 1 -> Titel 1. -/
structure HierarchyNode where
  kennzahl : String -- 3-digit-grouped hierarchical path, e.g. "010010020"
  bez      : String -- e.g. "Buch 1", "Abschnitt 1", "I."
  titel    : String -- e.g. "Allgemeiner Teil"
  deriving Repr, DecidableEq, BEq, Inhabited

/-- Depth of a Gliederungskennzahl (3 digits per level). -/
def HierarchyNode.level (h : HierarchyNode) : Nat :=
  h.kennzahl.length / 3

/-- Strip trailing "000" placeholder segments from a Gliederungskennzahl prefix. -/
private def stripZeroSegmentsGo : Nat → String → String
  | 0, s => s
  | fuel + 1, s =>
    if s.length > 3 && s.endsWith "000" then
      stripZeroSegmentsGo fuel (s.take (s.length - 3)).toString
    else
      s

/-- Expected parent Kennzahl (none for top-level 3-digit nodes; skips "000" placeholder levels). -/
def HierarchyNode.parentKennzahl (h : HierarchyNode) : Option String :=
  if h.kennzahl.length <= 3 then none
  else
    let trimmed := (h.kennzahl.take (h.kennzahl.length - 3)).toString
    let parent := stripZeroSegmentsGo (trimmed.length / 3) trimmed
    if parent == "000" || parent.isEmpty then none else some parent

/-- Amendment / status metadata (<standangabe>). -/
structure AmendmentEvent where
  standtyp       : String      -- "Stand", "Neuf", "Hinweis", "Sonst", "Aufh"
  kommentar      : String
  date           : Option Date := none
  bgblRef        : Option String := none
  isUnexecutable : Bool := false -- "nicht ausführbar" / gegenstandslose Änderung
  isPendingDoc   : Bool := false -- "dokumentarisch noch nicht abschließend bearbeitet"
  deriving Repr, DecidableEq, BEq, Inhabited

/-- Classification of a statutory cross-reference (Verweisung). -/
inductive CitationScope where
  | internal       -- within the same statute
  | external       -- to another German federal statute
  | externalKnownUnloaded -- points to a known federal statute in gii-toc.xml not in the loaded subset
  | unknownStatute -- mentions an abbreviation not found in registry
  deriving Repr, DecidableEq, BEq, Inhabited

instance : ToString CitationScope where
  toString
    | .internal              => "internal"
    | .external              => "external"
    | .externalKnownUnloaded => "external(unloaded)"
    | .unknownStatute        => "unknownStatute"

/-- Dynamic ("in der jeweils geltenden Fassung") vs static ("in der Fassung vom ...") reference. -/
inductive ReferenceModality where
  | unspecified
  | dynamic
  | staticRef
  deriving Repr, DecidableEq, BEq, Inhabited

/-- A single extracted statutory cross-reference (Verweisung). -/
structure CrossReference where
  rawText       : String
  scope         : CitationScope
  targetStatute : String           -- canonical jurabk / slug of target statute
  targetKey     : NormKey          -- e.g. § 280 or Art. 20
  rangeEndKey   : Option NormKey := none -- for "§§ 186 bis 193"
  absatz        : Option Nat := none     -- e.g. Abs. 2
  satz          : Option Nat := none     -- e.g. Satz 1
  modality      : ReferenceModality := .unspecified
  deriving Repr, DecidableEq, BEq, Inhabited

/-- Whether a norm establishes criminal penalties (Strafvorschrift) or administrative fines (Bußgeldvorschrift). -/
inductive SanctionKind where
  | none
  | criminal           -- Strafvorschrift ("Mit Freiheitsstrafe ... wird bestraft")
  | administrativeFine -- Bußgeldvorschrift ("Ordnungswidrig handelt, wer ...")
  | both
  deriving Repr, DecidableEq, BEq, Inhabited

instance : ToString SanctionKind where
  toString
    | .none               => "none"
    | .criminal           => "Strafvorschrift"
    | .administrativeFine => "Bußgeldvorschrift"
    | .both               => "Straf-/Bußgeldvorschrift"

/-- A single statutory norm (<norm> with <enbez>). -/
structure Norm where
  doknr              : String
  designator         : NormDesignator
  title              : String
  status             : NormStatus
  sanctionKind       : SanctionKind := .none
  gliederungKennzahl : Option String := none
  absatzCount        : Nat := 0        -- number of explicit numbered paragraphs (1), (2), ...
  maxAbsatz          : Nat := 0        -- highest explicit paragraph number (handles e.g. (2a) -> 2)
  repealedMembers    : Array NormKey := #[] -- expanded members of "(XXXX) §§ 3 bis 6"
  refs               : Array CrossReference := #[]
  deriving Repr, DecidableEq, BEq, Inhabited

/-- A German federal statute or ordinance (<dokumente>). -/
structure Statute where
  slug              : String           -- gii URL slug, e.g. "bgb", "gg", "stgb"
  doknr             : String           -- e.g. "BJNR001950896"
  jurabk            : String           -- e.g. "BGB", "GG"
  amtabk            : String := ""     -- official abbreviation if present
  langue            : String           -- full official title
  buildDate         : String := ""
  ausfertigungDatum : Option Date := none
  fundstelle        : String := ""     -- e.g. "BGBl 1949, 1"
  standangaben      : Array AmendmentEvent := #[]
  hierarchy         : Array HierarchyNode := #[]
  norms             : Array Norm := #[]
  deriving Repr, DecidableEq, BEq, Inhabited

/-- Severity level of a structural fault. -/
inductive Severity where
  | error
  | warning
  | info
  deriving Repr, DecidableEq, BEq, Inhabited

instance : ToString Severity where
  toString
    | .error   => "ERROR"
    | .warning => "WARNING"
    | .info    => "INFO"

/-- Exhaustive taxonomy of structural faults checked by the Lean verifier. -/
inductive FaultKind where
  | duplicateNormDesignator
  | invalidGliederungKennzahl
  | brokenHierarchyParent
  | orphanNormGliederung
  | danglingInternalRef
  | danglingExternalRef
  | refToRepealedNorm
  | absatzOutOfBounds
  | brokenSanctionRef
  | invalidNormRange
  | unexecutableAmendment
  | pendingAmendmentDocumentation
  | amendmentBeforeEnactment
  | missingEnactmentDate
  deriving Repr, DecidableEq, BEq, Inhabited, Hashable

instance : ToString FaultKind where
  toString
    | .duplicateNormDesignator       => "duplicateNormDesignator"
    | .invalidGliederungKennzahl     => "invalidGliederungKennzahl"
    | .brokenHierarchyParent         => "brokenHierarchyParent"
    | .orphanNormGliederung          => "orphanNormGliederung"
    | .danglingInternalRef           => "danglingInternalRef"
    | .danglingExternalRef           => "danglingExternalRef"
    | .refToRepealedNorm             => "refToRepealedNorm"
    | .absatzOutOfBounds             => "absatzOutOfBounds"
    | .brokenSanctionRef             => "brokenSanctionRef"
    | .invalidNormRange              => "invalidNormRange"
    | .unexecutableAmendment         => "unexecutableAmendment"
    | .pendingAmendmentDocumentation => "pendingAmendmentDocumentation"
    | .amendmentBeforeEnactment      => "amendmentBeforeEnactment"
    | .missingEnactmentDate          => "missingEnactmentDate"

/-- A structured diagnostic finding produced by the Lean 4 verifier. -/
structure Fault where
  kind       : FaultKind
  severity   : Severity
  statute    : String          -- source statute jurabk
  sourceNorm : Option String   -- source norm designator (if norm-level)
  target     : Option String   -- target statute/norm (if ref-level)
  message    : String
  deriving Repr, DecidableEq, BEq, Inhabited

instance : ToString Fault where
  toString f :=
    let loc := match f.sourceNorm with
      | some n => s!"{f.statute} {n}"
      | none   => f.statute
    let tgt := match f.target with
      | some t => s!" -> {t}"
      | none   => ""
    s!"[{f.severity}] ({f.kind}) {loc}{tgt}: {f.message}"

end GermanLaw
