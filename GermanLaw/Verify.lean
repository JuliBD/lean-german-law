import Std.Data.HashMap
import Std.Data.HashSet
import GermanLaw.Types

/-
  GermanLaw.Verify
  Formal structural verification engine for German federal statutes.

  Checks:
  1. Hierarchy integrity (Gliederungskennzahl format, parent existence, norm attachment)
  2. Norm uniqueness (duplicate active norm designators within a statute)
  3. Amendment chronology & legislative defects (unexecutable amendments, pending docs,
     amendment dates preceding enactment)
  4. Internal & external cross-reference resolution (Verweisungen)
  5. Citations to repealed norms (including expanded "(XXXX) §§ a bis b" ranges)
  6. Subdivision bounds checking (Absatz N exceeding norm's paragraph count)
  7. Range ordering validity ("§§ a bis b" with a > b)
-/

namespace GermanLaw

/-- Extract the leading numeric portion of a norm label, e.g. "312g" -> some 312. -/
def parseLeadingNat (s : String) : Option Nat :=
  let digits := s.toList.takeWhile Char.isDigit
  if digits.isEmpty then none
  else (String.ofList digits).toNat?

/-- Lookup table for a single statute's norms, repealed members, and hierarchy nodes. -/
structure StatuteIndex where
  statute         : Statute
  hierarchySet    : Std.HashSet String
  activeNorms     : Std.HashMap NormKey Norm
  repealedNorms   : Std.HashMap NormKey String -- maps repealed NormKey -> source norm label
  allNormKeys     : Std.HashSet NormKey

/-- Build an indexed representation of a single statute for O(1) structural checks. -/
def buildStatuteIndex (s : Statute) : StatuteIndex := Id.run do
  let mut hSet : Std.HashSet String := {}
  for h in s.hierarchy do
    hSet := hSet.insert h.kennzahl

  let mut active : Std.HashMap NormKey Norm := {}
  let mut repealed : Std.HashMap NormKey String := {}
  let mut allKeys : Std.HashSet NormKey := {}

  for n in s.norms do
    let k := n.designator.key
    match n.designator.kind with
    | .repealedRange =>
      for m in n.repealedMembers do
        repealed := repealed.insert m n.designator.raw
        allKeys := allKeys.insert m
    | .paragraph | .article | .annex =>
      allKeys := allKeys.insert k
      if n.status == .repealed || n.status == .placeholder then
        repealed := repealed.insert k n.designator.raw
      else
        active := active.insert k n
    | _ =>
      pure ()

  return {
    statute := s
    hierarchySet := hSet
    activeNorms := active
    repealedNorms := repealed
    allNormKeys := allKeys
  }

/-- Corpus-wide index keyed by canonical jurabk and slug (uppercased). -/
abbrev CorpusIndex := Std.HashMap String StatuteIndex

def normalizeStatuteKey (s : String) : String :=
  s.trimAscii.toString.toUpper

def buildCorpusIndex (statutes : Array Statute) : CorpusIndex := Id.run do
  let mut idx : CorpusIndex := {}
  for s in statutes do
    let sIdx := buildStatuteIndex s
    idx := idx.insert (normalizeStatuteKey s.jurabk) sIdx
    idx := idx.insert (normalizeStatuteKey s.slug) sIdx
    if !s.amtabk.isEmpty then
      idx := idx.insert (normalizeStatuteKey s.amtabk) sIdx
  return idx

/-- Check whether any 3-digit ancestor prefix of `kennzahl` exists in `seen`. -/
private def hasAnyAncestor (seen : Std.HashSet String) (kennzahl : String) : Bool :=
  let rec go (fuel : Nat) (cur : String) : Bool :=
    match fuel with
    | 0 => false
    | f + 1 =>
      if cur.length <= 3 then false
      else
        let parent := (cur.take (cur.length - 3)).toString
        if seen.contains parent then true
        else go f parent
  go (kennzahl.length / 3) kennzahl

/-- 1. Verify Gliederungseinheit tree structure & norm hierarchy attachment. -/
def verifyHierarchy (s : Statute) : Array Fault := Id.run do
  let mut faults : Array Fault := #[]
  let mut seen : Std.HashSet String := {}

  for h in s.hierarchy do
    if h.kennzahl.isEmpty || h.kennzahl.length % 3 != 0 || !h.kennzahl.all Char.isDigit then
      faults := faults.push {
        kind := .invalidGliederungKennzahl
        severity := .warning
        statute := s.jurabk
        sourceNorm := none
        target := some h.kennzahl
        message := s!"Gliederungskennzahl '{h.kennzahl}' ({h.bez}) is not a 3-digit-grouped numeric path"
      }
    else
      match h.parentKennzahl with
      | some parent =>
        if !seen.contains parent && !hasAnyAncestor seen h.kennzahl then
          faults := faults.push {
            kind := .brokenHierarchyParent
            severity := .warning
            statute := s.jurabk
            sourceNorm := none
            target := some parent
            message := s!"Gliederung '{h.kennzahl}' ({h.bez}) has no ancestor in statute tree (expected parent '{parent}')"
          }
      | none => pure ()
    seen := seen.insert h.kennzahl

  for n in s.norms do
    match n.gliederungKennzahl with
    | some k =>
      if !k.isEmpty && !seen.contains k then
        faults := faults.push {
          kind := .orphanNormGliederung
          severity := .error
          statute := s.jurabk
          sourceNorm := some (toString n.designator)
          target := some k
          message := s!"Norm attaches to nonexistent Gliederungskennzahl '{k}'"
        }
    | none => pure ()

  return faults

/-- 2. Verify no duplicate active norm designators exist inside a statute. -/
def verifyDuplicateNorms (s : Statute) : Array Fault := Id.run do
  let mut faults : Array Fault := #[]
  let mut seen : Std.HashMap NormKey String := {}
  for n in s.norms do
    match n.designator.kind with
    | .paragraph | .article | .annex =>
      let k := n.designator.key
      match seen.get? k with
      | some firstDokNr =>
        faults := faults.push {
          kind := .duplicateNormDesignator
          severity := .error
          statute := s.jurabk
          sourceNorm := some (toString n.designator)
          target := some firstDokNr
          message := s!"Duplicate norm designator '{toString k}' (doknr {n.doknr} duplicates {firstDokNr})"
        }
      | none =>
        seen := seen.insert k n.doknr
    | _ => pure ()
  return faults

/-- 3. Verify amendment metadata, unexecutable amendments, and enactment chronology. -/
def verifyAmendments (s : Statute) : Array Fault := Id.run do
  let mut faults : Array Fault := #[]

  if s.ausfertigungDatum.isNone then
    faults := faults.push {
      kind := .missingEnactmentDate
      severity := .info
      statute := s.jurabk
      sourceNorm := none
      target := none
      message := "Statute metadata is missing <ausfertigung-datum>"
    }

  for ev in s.standangaben do
    if ev.isUnexecutable then
      faults := faults.push {
        kind := .unexecutableAmendment
        severity := .error
        statute := s.jurabk
        sourceNorm := none
        target := ev.bgblRef
        message := s!"Unexecutable legislative amendment recorded ({ev.standtyp}): {ev.kommentar}"
      }
    if ev.isPendingDoc then
      faults := faults.push {
        kind := .pendingAmendmentDocumentation
        severity := .info
        statute := s.jurabk
        sourceNorm := none
        target := ev.bgblRef
        message := s!"Pending documentary consolidation ({ev.standtyp}): {ev.kommentar}"
      }
    -- Only check enactment chronology on actual amendment/re-promulgation records ("Stand" / "Neuf"),
    -- excluding predecessor-replacement ("Ersetzt ...") and enabling-statute ("in Kraft gem. ...") notes.
    let komLow := ev.kommentar.toLower
    let isAmendRecord := ev.standtyp == "Stand" || ev.standtyp == "Neuf"
    let isPredecessorNote := (komLow.splitOn "ersetzt").length > 1 || (komLow.splitOn "in kraft").length > 1
    if isAmendRecord && !isPredecessorNote then
      match s.ausfertigungDatum, ev.date with
      | some enactDate, some amendDate =>
        if amendDate < enactDate then
          faults := faults.push {
            kind := .amendmentBeforeEnactment
            severity := .warning
            statute := s.jurabk
            sourceNorm := none
            target := some (toString amendDate)
            message := s!"Amendment date {amendDate} precedes statute enactment date {enactDate} ({ev.kommentar})"
          }
      | _, _ => pure ()

  return faults

/-- Helper to check a single target NormKey against a target StatuteIndex. -/
private def checkTargetKey
    (srcStatute : String)
    (srcNorm : String)
    (sanction : SanctionKind)
    (ref : CrossReference)
    (targetKey : NormKey)
    (targetIdx : StatuteIndex)
    (isInternal : Bool)
    (checkAbsatz : Bool)
    : Array Fault := Id.run do
  let mut faults : Array Fault := #[]
  let targetLabel := s!"{targetIdx.statute.jurabk} {toString targetKey}"
  let isSanction := sanction != .none && ref.modality != .staticRef
  let sanctionPrefix := if isSanction then s!"[{toString sanction}] " else ""

  if let some activeNorm := targetIdx.activeNorms.get? targetKey then
    if checkAbsatz then
      match ref.absatz with
      | some absNum =>
        if absNum > 0 && activeNorm.maxAbsatz > 0 && absNum > activeNorm.maxAbsatz then
          faults := faults.push {
            kind := if isSanction then .brokenSanctionRef else .absatzOutOfBounds
            severity := if isSanction then .error else .warning
            statute := srcStatute
            sourceNorm := some srcNorm
            target := some s!"{targetLabel} Abs. {absNum}"
            message := s!"{sanctionPrefix}Cites Abs. {absNum}, but {targetLabel} only has numbered paragraphs up to ({activeNorm.maxAbsatz}) [raw: \"{ref.rawText}\"]"
          }
      | none => pure ()
  else if let some repealedSrc := targetIdx.repealedNorms.get? targetKey then
    let sev := if ref.modality == .staticRef then Severity.info else Severity.error
    faults := faults.push {
      kind := if isSanction then .brokenSanctionRef else .refToRepealedNorm
      severity := sev
      statute := srcStatute
      sourceNorm := some srcNorm
      target := some targetLabel
      message := s!"{sanctionPrefix}Cites repealed norm {targetLabel} (repealed entry: {repealedSrc}) [raw: \"{ref.rawText}\"]"
    }
  else
    let sev := if ref.modality == .staticRef then Severity.info else Severity.error
    faults := faults.push {
      kind := if isSanction then .brokenSanctionRef else if isInternal then .danglingInternalRef else .danglingExternalRef
      severity := sev
      statute := srcStatute
      sourceNorm := some srcNorm
      target := some targetLabel
      message := s!"{sanctionPrefix}Referenced norm {targetLabel} does not exist in {targetIdx.statute.jurabk} [raw: \"{ref.rawText}\"]"
    }

  return faults

/-- 4. Verify all cross-references (Verweisungen) originating in a statute against the corpus index. -/
def verifyCrossReferences (corpus : CorpusIndex) (sIdx : StatuteIndex) : Array Fault := Id.run do
  let mut faults : Array Fault := #[]
  let s := sIdx.statute

  for n in s.norms do
    -- Only check references inside live substantive norms:
    -- skip TOC, repealed ranges, enacting preambles (Eingangsformel cites enabling statutes),
    -- and Unification Treaty appendices (Anhang EV quotes historic cross-statute transitional text).
    if n.status != .inForce then
      continue
    if n.designator.kind == .toc || n.designator.kind == .repealedRange || n.designator.kind == .preamble then
      continue
    if n.designator.raw.startsWith "Anhang EV" then
      continue

    let srcNormLabel := toString n.designator

    for ref in n.refs do
      -- Range ordering check ("§§ 10 bis 5")
      if let some endKey := ref.rangeEndKey then
        match parseLeadingNat ref.targetKey.label, parseLeadingNat endKey.label with
        | some a, some b =>
          if a > b then
            faults := faults.push {
              kind := .invalidNormRange
              severity := .error
              statute := s.jurabk
              sourceNorm := some srcNormLabel
              target := some s!"{toString ref.targetKey} bis {toString endKey}"
              message := s!"Inverted norm range ({a} > {b}) [raw: \"{ref.rawText}\"]"
            }
        | _, _ => pure ()

      match ref.scope with
      | .internal =>
        let fs := checkTargetKey s.jurabk srcNormLabel n.sanctionKind ref ref.targetKey sIdx true true
        faults := faults ++ fs
        if let some endKey := ref.rangeEndKey then
          let fsEnd := checkTargetKey s.jurabk srcNormLabel n.sanctionKind ref endKey sIdx true false
          faults := faults ++ fsEnd
      | .external =>
        let tKey := normalizeStatuteKey ref.targetStatute
        if let some targetIdx := corpus.get? tKey then
          let fs := checkTargetKey s.jurabk srcNormLabel n.sanctionKind ref ref.targetKey targetIdx false true
          faults := faults ++ fs
          if let some endKey := ref.rangeEndKey then
            let fsEnd := checkTargetKey s.jurabk srcNormLabel n.sanctionKind ref endKey targetIdx false false
            faults := faults ++ fsEnd
      | .externalKnownUnloaded =>
        -- Known federal statute in gii-toc.xml that is not part of the loaded subset;
        -- still check if it happens to be loaded in `corpus`.
        let tKey := normalizeStatuteKey ref.targetStatute
        if let some targetIdx := corpus.get? tKey then
          let fs := checkTargetKey s.jurabk srcNormLabel n.sanctionKind ref ref.targetKey targetIdx false true
          faults := faults ++ fs
          if let some endKey := ref.rangeEndKey then
            let fsEnd := checkTargetKey s.jurabk srcNormLabel n.sanctionKind ref endKey targetIdx false false
            faults := faults ++ fsEnd
      | .unknownStatute =>
        pure ()

  return faults

/-- Aggregated metrics and findings for a verified corpus. -/
structure CorpusAuditResult where
  statuteCount     : Nat
  normCount        : Nat
  activeNormCount  : Nat
  repealedCount    : Nat
  hierarchyCount   : Nat
  totalRefs        : Nat
  internalRefs     : Nat
  externalRefs     : Nat
  unloadedRefs     : Nat
  faults           : Array Fault
  deriving Repr, Inhabited

/-- Run all structural checks across a corpus of German federal statutes. -/
def verifyCorpus (statutes : Array Statute) : CorpusAuditResult := Id.run do
  let corpusIdx := buildCorpusIndex statutes
  let mut normCount := 0
  let mut activeNormCount := 0
  let mut repealedCount := 0
  let mut hierarchyCount := 0
  let mut totalRefs := 0
  let mut internalRefs := 0
  let mut externalRefs := 0
  let mut unloadedRefs := 0
  let mut faults : Array Fault := #[]

  for s in statutes do
    hierarchyCount := hierarchyCount + s.hierarchy.size
    normCount := normCount + s.norms.size
    for n in s.norms do
      if n.status == .inForce && n.designator.kind != .toc then
        activeNormCount := activeNormCount + 1
      else if n.status == .repealed then
        repealedCount := repealedCount + 1
      totalRefs := totalRefs + n.refs.size
      for r in n.refs do
        match r.scope with
        | .internal => internalRefs := internalRefs + 1
        | .external => externalRefs := externalRefs + 1
        | .externalKnownUnloaded =>
          if corpusIdx.contains (normalizeStatuteKey r.targetStatute) then
            externalRefs := externalRefs + 1
          else
            unloadedRefs := unloadedRefs + 1
        | .unknownStatute => pure ()

    faults := faults ++ verifyHierarchy s
    faults := faults ++ verifyDuplicateNorms s
    faults := faults ++ verifyAmendments s
    if let some sIdx := corpusIdx.get? (normalizeStatuteKey s.slug) then
      faults := faults ++ verifyCrossReferences corpusIdx sIdx
    else if let some sIdx := corpusIdx.get? (normalizeStatuteKey s.jurabk) then
      faults := faults ++ verifyCrossReferences corpusIdx sIdx

  return {
    statuteCount := statutes.size
    normCount
    activeNormCount
    repealedCount
    hierarchyCount
    totalRefs
    internalRefs
    externalRefs
    unloadedRefs
    faults
  }

/-- Pure Boolean predicate: statute has a structurally valid Gliederung tree. -/
def hasValidHierarchy (s : Statute) : Bool :=
  (verifyHierarchy s).isEmpty

/-- Pure Boolean predicate: statute has no duplicate norm designators. -/
def hasUniqueNorms (s : Statute) : Bool :=
  (verifyDuplicateNorms s).isEmpty

/-- Pure Boolean predicate: statute has no unexecutable amendments. -/
def hasExecutableAmendments (s : Statute) : Bool :=
  s.standangaben.all (fun ev => !ev.isUnexecutable)

end GermanLaw
