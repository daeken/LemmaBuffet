import Mathlib.Algebra.BigOperators.Group.Finset.Basic

/-!
# Attainable sums on finite sets

When contributions depend only on an index and its own choice, attainable sums on
disjoint sets can be computed separately and then added.
-/

open scoped BigOperators

namespace LemmaBuffet.Finset

variable {α β M : Type*} [AddCommMonoid M]

/-- A target sum is attainable on `s` if some global choice function realizes it.
Only the values of the function on `s` contribute to the sum. -/
def AttainableSum (s : Finset α) (contribution : α → β → M) (target : M) : Prop :=
  ∃ choice : α → β, (∑ i ∈ s, contribution i (choice i)) = target

/-- On a disjoint union, a target is attainable exactly when it is the sum of
attainable targets on the two parts. The two parts may use different choice functions:
disjointness lets their choices be combined without conflict. -/
theorem attainableSum_union_iff [DecidableEq α] {s t : Finset α}
    (h : Disjoint s t) (contribution : α → β → M) (target : M) :
    AttainableSum (s ∪ t) contribution target ↔
      ∃ a b, AttainableSum s contribution a ∧ AttainableSum t contribution b ∧
        a + b = target := by
  constructor
  · rintro ⟨choice, hsum⟩
    rw [Finset.sum_union h] at hsum
    exact ⟨_, _, ⟨choice, rfl⟩, ⟨choice, rfl⟩, hsum⟩
  · rintro ⟨a, b, ⟨left, hleft⟩, ⟨right, hright⟩, hab⟩
    let choice : α → β := fun i => if i ∈ s then left i else right i
    have hs : (∑ i ∈ s, contribution i (choice i)) = a := by
      rw [← hleft]
      exact Finset.sum_congr rfl fun i hi => by simp [choice, hi]
    have ht : (∑ i ∈ t, contribution i (choice i)) = b := by
      rw [← hright]
      refine Finset.sum_congr rfl fun i hi => ?_
      have hnot : i ∉ s := fun his => Finset.disjoint_left.mp h his hi
      simp [choice, hnot]
    exact ⟨choice, by rw [Finset.sum_union h, hs, ht, hab]⟩

/-- Fixing the choice at a fresh index reduces attainment to finding two compatible
sums, one from each disjoint part. The contribution at the fixed index is added
rather than subtracted, so the statement also applies to natural-number sums. -/
theorem attainableSum_insert_fixed_iff [DecidableEq α] {s t : Finset α} {i : α}
    (h : Disjoint s t) (his : i ∉ s) (hit : i ∉ t)
    (contribution : α → β → M) (value : β) (target : M) :
    (∃ choice : α → β, choice i = value ∧
      (∑ j ∈ insert i (s ∪ t), contribution j (choice j)) = target) ↔
    ∃ a b, AttainableSum s contribution a ∧ AttainableSum t contribution b ∧
      a + contribution i value + b = target := by
  have hi : i ∉ s ∪ t := by simp [his, hit]
  constructor
  · rintro ⟨choice, hchoice, hsum⟩
    rw [Finset.sum_insert hi, hchoice, Finset.sum_union h] at hsum
    exact ⟨_, _, ⟨choice, rfl⟩, ⟨choice, rfl⟩, by simpa only [add_assoc, add_left_comm, add_comm] using hsum⟩
  · rintro ⟨a, b, ha, hb, hab⟩
    obtain ⟨choice, hsum⟩ := (attainableSum_union_iff h contribution (a + b)).mpr
      ⟨a, b, ha, hb, rfl⟩
    let fixed : α → β := fun j => if j = i then value else choice j
    have hfixed : (∑ j ∈ s ∪ t, contribution j (fixed j)) = a + b := by
      rw [← hsum]
      refine Finset.sum_congr rfl fun j hj => ?_
      have hne : j ≠ i := fun he => hi (he ▸ hj)
      simp [fixed, hne]
    refine ⟨fixed, by simp [fixed], ?_⟩
    rw [Finset.sum_insert hi, hfixed]
    simpa only [fixed, if_pos rfl, add_assoc, add_left_comm, add_comm] using hab

end LemmaBuffet.Finset
