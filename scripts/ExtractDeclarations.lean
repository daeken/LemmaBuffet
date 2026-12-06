-- Deliberately not a `module`: the tooling metadata in imported .olean.server
-- files must be visible during ordinary CLI elaboration, not just in the editor.
import Lean
import LemmaBuffet
import Mathlib.Data.Finset.Filter

open Lean Elab Command

set_option pp.piBinderNames true

run_cmd do
  let input ← IO.FS.readFile "catalog/selection.json"
  let names : Array String ← ofExcept ((Json.parse input).bind fromJson?)
  let entries ← liftTermElabM do
    let env ← getEnv
    names.mapM fun (spelling : String) => do
      let name := spelling.toName
      let some info := env.find? name
        | throwError "Catalog declaration not found: {spelling}"
      let some idx := env.getModuleIdxFor? name
        | throwError "Catalog declaration has no imported module: {spelling}"
      let moduleName := env.allImportedModuleNames[idx.toNat]!
      let signature ← Meta.ppExpr info.type
      let documentation ← findSimpleDocString? env name
      let range := (← findDeclarationRanges? name).map (·.range)
      return Json.mkObj [
        ("name", toJson info.name.toString),
        ("signature", toJson (signature.pretty 100)),
        ("documentation", toJson documentation),
        ("module", toJson moduleName.toString),
        ("start_line", toJson <| range.map (·.pos.line)),
        ("end_line", toJson <| range.map (·.endPos.line))]
  IO.println (Json.arr entries).compress
