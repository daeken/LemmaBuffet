import Mathlib.Data.Finset.Card
import Mathlib.Data.Nat.Dist

/-!
# Stability of finite predicate counts

These lemmas compare two filters on the same sample. They state the bounds in terms of
pointwise predicate disagreement, so callers need not construct set differences or supply
`DecidableEq` on the sample's element type.
-/

namespace LemmaBuffet.Finset

variable {α : Type*}

private theorem card_filter_eq_add (s : Finset α) (p q : α → Prop)
    [DecidablePred p] [DecidablePred q] :
    (s.filter p).card =
      (s.filter fun x => p x ∧ q x).card + (s.filter fun x => p x ∧ ¬q x).card := by
  simpa only [Finset.filter_filter] using
    (Finset.card_filter_add_card_filter_not (s := s.filter p) q).symm

/-- Elements passing both predicates cancel when comparing counts: only the two directions
of disagreement contribute to the distance. -/
theorem dist_card_filter_eq_dist_card_filter_diff (s : Finset α) (p q : α → Prop)
    [DecidablePred p] [DecidablePred q] :
    Nat.dist (s.filter p).card (s.filter q).card =
      Nat.dist (s.filter fun x => p x ∧ ¬q x).card (s.filter fun x => q x ∧ ¬p x).card := by
  rw [card_filter_eq_add s p q, card_filter_eq_add s q p]
  have h : (s.filter fun x => q x ∧ p x) = s.filter fun x => p x ∧ q x :=
    Finset.filter_congr fun _ _ => and_comm
  rw [h, Nat.dist_add_add_left]

/-- The change in the number of passing elements is bounded by the number of elements
whose predicate value changes. This turns a pointwise disagreement budget into a count bound. -/
theorem dist_card_filter_le_card_filter_disagree (s : Finset α) (p q : α → Prop)
    [DecidablePred p] [DecidablePred q] :
    Nat.dist (s.filter p).card (s.filter q).card ≤ (s.filter fun x => ¬(p x ↔ q x)).card := by
  have hp : (s.filter fun x => p x ∧ ¬q x).card ≤ (s.filter fun x => ¬(p x ↔ q x)).card :=
    Finset.card_le_card fun _ hx => by
      obtain ⟨hs, hp, hnq⟩ := Finset.mem_filter.mp hx
      exact Finset.mem_filter.mpr ⟨hs, fun h => hnq (h.mp hp)⟩
  have hq : (s.filter fun x => q x ∧ ¬p x).card ≤ (s.filter fun x => ¬(p x ↔ q x)).card :=
    Finset.card_le_card fun _ hx => by
      obtain ⟨hs, hq, hnp⟩ := Finset.mem_filter.mp hx
      exact Finset.mem_filter.mpr ⟨hs, fun h => hnp (h.mpr hq)⟩
  rw [dist_card_filter_eq_dist_card_filter_diff]
  unfold Nat.dist
  omega

end LemmaBuffet.Finset
