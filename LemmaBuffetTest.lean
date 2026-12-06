import LemmaBuffet

open LemmaBuffet.Finset

private def sample : Finset Nat := {0, 1, 2, 3}

-- One element switches in each direction, so the distance is zero despite disagreement.
example : Nat.dist (sample.filter (· ≤ 1)).card
    (sample.filter fun x => x = 1 ∨ x = 2).card = 0 := by
  rw [dist_card_filter_eq_dist_card_filter_diff]
  decide

-- When every disagreement goes in the same direction, the bound is sharp.
example : Nat.dist (sample.filter (· ≤ 2)).card (sample.filter (· ≤ 0)).card = 2 := by
  apply Nat.le_antisymm
  · calc
      _ ≤ (sample.filter fun x => ¬(x ≤ 2 ↔ x ≤ 0)).card :=
        dist_card_filter_le_card_filter_disagree _ _ _
      _ = 2 := by decide
  · decide

section AttainableSumExamples

variable {α β M : Type*} [DecidableEq α] [AddCommMonoid M]
variable {s t : Finset α} (h : Disjoint s t) (contribution : α → β → M)

-- Decompose a target without inspecting the global choice that produced it.
example {target : M} (htarget : AttainableSum (s ∪ t) contribution target) :
    ∃ a b, AttainableSum s contribution a ∧ AttainableSum t contribution b ∧ a + b = target :=
  (attainableSum_union_iff h contribution target).mp htarget

-- Each part can use its own constant choice.
example (x y : β) :
    AttainableSum (s ∪ t) contribution
      ((∑ i ∈ s, contribution i x) + (∑ i ∈ t, contribution i y)) :=
  (attainableSum_union_iff h contribution _).mpr
    ⟨_, _, ⟨fun _ => x, rfl⟩, ⟨fun _ => y, rfl⟩, rfl⟩

-- Fix the middle choice while realizing arbitrary constant choices on each side.
example {i : α} (his : i ∉ s) (hit : i ∉ t) (x fixed y : β) :
    ∃ choice : α → β, choice i = fixed ∧
      (∑ j ∈ insert i (s ∪ t), contribution j (choice j)) =
        (∑ j ∈ s, contribution j x) + contribution i fixed +
          (∑ j ∈ t, contribution j y) :=
  (attainableSum_insert_fixed_iff h his hit contribution fixed _).mpr
    ⟨_, _, ⟨fun _ => x, rfl⟩, ⟨fun _ => y, rfl⟩, rfl⟩

end AttainableSumExamples
