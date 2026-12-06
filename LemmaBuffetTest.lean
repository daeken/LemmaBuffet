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
