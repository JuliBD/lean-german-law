import Lean.Data.Json
import GermanLaw.Types

/-
  GermanLaw.Json
  JSON codecs for loading parsed German federal statute corpora and emitting
  machine-readable structural audit reports.
-/

namespace GermanLaw

open Lean (Json ToJson FromJson toJson fromJson?)

deriving instance ToJson, FromJson for Date
deriving instance ToJson, FromJson for NormKind
deriving instance ToJson, FromJson for NormDesignator
deriving instance ToJson, FromJson for NormKey
deriving instance ToJson, FromJson for NormStatus
deriving instance ToJson, FromJson for HierarchyNode
deriving instance ToJson, FromJson for AmendmentEvent
deriving instance ToJson, FromJson for CitationScope
deriving instance ToJson, FromJson for ReferenceModality
deriving instance ToJson, FromJson for CrossReference
deriving instance ToJson, FromJson for SanctionKind
deriving instance ToJson, FromJson for Norm
deriving instance ToJson, FromJson for Statute
deriving instance ToJson, FromJson for Severity
deriving instance ToJson, FromJson for FaultKind
deriving instance ToJson, FromJson for Fault

end GermanLaw
