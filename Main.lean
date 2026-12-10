import Lean.Data.Json
import GermanLaw.Types
import GermanLaw.Json
import GermanLaw.Verify
import GermanLaw.CorpusData

/-
  Main entry point for `german-law-lint`:
  Lean 4 Structural Linter for German Federal Law.

  Usage:
    lake exe german-law-lint                           # Lint compiled Lean statute modules
    lake exe german-law-lint --json-dir data/parsed    # Lint parsed JSON corpus (scales to all 6,153 statutes)
    lake exe german-law-lint --json-out reports/audit.json --max-print 50
-/

open Lean (Json ToJson FromJson toJson fromJson?)
open GermanLaw

deriving instance Lean.ToJson for GermanLaw.CorpusAuditResult

structure CliConfig where
  jsonDir   : Option System.FilePath := none
  jsonOut   : Option System.FilePath := none
  maxPrint  : Nat := 40
  onlyErrors : Bool := false

def parseArgs (args : List String) : Except String CliConfig := do
  let rec go (rest : List String) (cfg : CliConfig) : Except String CliConfig :=
    match rest with
    | [] => .ok cfg
    | "--json-dir" :: dir :: tail => go tail { cfg with jsonDir := some dir }
    | "--json-out" :: out :: tail => go tail { cfg with jsonOut := some out }
    | "--max-print" :: nStr :: tail =>
      match nStr.toNat? with
      | some n => go tail { cfg with maxPrint := n }
      | none   => .error s!"Invalid --max-print value: {nStr}"
    | "--errors-only" :: tail => go tail { cfg with onlyErrors := true }
    | flag :: _ => .error s!"Unknown CLI argument: {flag}"
  go args {}

def loadJsonCorpus (dir : System.FilePath) : IO (Array Statute) := do
  let entries ← dir.readDir
  let mut jsonFiles : Array System.FilePath := #[]
  for e in entries do
    if e.fileName.endsWith ".json" && e.fileName != "_manifest.json" && e.fileName != "_registry.json" then
      jsonFiles := jsonFiles.push e.path
  jsonFiles := jsonFiles.qsort (fun a b => a.toString < b.toString)

  let mut statutes : Array Statute := #[]
  for path in jsonFiles do
    let content ← IO.FS.readFile path
    match Json.parse content with
    | .error err =>
      IO.eprintln s!"[parse error] {path}: {err}"
    | .ok j =>
      match (fromJson? j : Except String Statute) with
      | .error err =>
        IO.eprintln s!"[decode error] {path}: {err}"
      | .ok s =>
        statutes := statutes.push s
  return statutes

def countByKind (faults : Array Fault) : Array (FaultKind × Nat) := Id.run do
  let mut m : Std.HashMap FaultKind Nat := {}
  for f in faults do
    let prev := m.getD f.kind 0
    m := m.insert f.kind (prev + 1)
  let arr := m.toArray
  return arr.qsort (fun a b => a.2 > b.2)

def main (args : List String) : IO UInt32 := do
  let cfg ← match parseArgs args with
    | .ok c => pure c
    | .error msg =>
      IO.eprintln s!"Error: {msg}"
      return 2

  let statutes ← match cfg.jsonDir with
    | some dir =>
      IO.println s!"Loading parsed statutes from {dir} ..."
      loadJsonCorpus dir
    | none =>
      IO.println s!"Verifying {compiledStatutes.size} compiled Lean 4 statute modules ..."
      pure compiledStatutes

  let result := verifyCorpus statutes
  let filteredFaults :=
    if cfg.onlyErrors then result.faults.filter (fun f => f.severity == .error)
    else result.faults

  let errorCount   := result.faults.foldl (fun acc f => if f.severity == .error then acc + 1 else acc) 0
  let warningCount := result.faults.foldl (fun acc f => if f.severity == .warning then acc + 1 else acc) 0
  let infoCount    := result.faults.foldl (fun acc f => if f.severity == .info then acc + 1 else acc) 0

  IO.println "============================================================"
  IO.println "  lean-german-law :: Structural Verification Report         "
  IO.println "============================================================"
  IO.println s!"  Statutes verified     : {result.statuteCount}"
  IO.println s!"  Total XML norms       : {result.normCount} (active: {result.activeNormCount}, repealed: {result.repealedCount})"
  IO.println s!"  Hierarchy nodes       : {result.hierarchyCount}"
  IO.println s!"  Cross-references      : {result.totalRefs} (internal: {result.internalRefs}, external loaded: {result.externalRefs}, external unloaded: {result.unloadedRefs})"
  IO.println s!"  Findings              : {result.faults.size} total ({errorCount} errors, {warningCount} warnings, {infoCount} info)"
  IO.println "------------------------------------------------------------"

  for (k, count) in countByKind result.faults do
    IO.println s!"    {toString k}: {count}"

  if !filteredFaults.isEmpty && cfg.maxPrint > 0 then
    IO.println "------------------------------------------------------------"
    let limit := min filteredFaults.size cfg.maxPrint
    IO.println s!"  Sample findings (showing {limit} of {filteredFaults.size}):"
    for i in [:limit] do
      IO.println s!"    {filteredFaults[i]!}"

  if let some outPath := cfg.jsonOut then
    if let some parent := outPath.parent then
      IO.FS.createDirAll parent
    IO.FS.writeFile outPath (toJson result).compress
    IO.println s!"Wrote JSON audit report to {outPath}"

  return 0
