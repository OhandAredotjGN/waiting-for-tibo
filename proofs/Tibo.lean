import Std
namespace Tibo
-- One unit of capacity. x is the fraction consumed before the shock.
def run (p a b x : Rat) := x*a + (1-p)*(1-x)*b + p*b
def save (p b s : Rat) := (1-p)*b + p*(b+s)

theorem liquid (p a b : Rat) :
    run p a b 0 ≤ run p a b 1 ↔ (1-p)*b ≤ a := by
  unfold run
  grind

theorem bank (p a b s : Rat) :
    save p b s ≤ run p a b 1 ↔ (1-p)*b + p*s ≤ a := by
  unfold run save
  grind

-- A partial redemption cannot beat both endpoints, even with a salvage value.
theorem noHedge (p a b s x : Rat) (hp : 0 ≤ p) (hs : 0 ≤ s)
    (hx : 0 ≤ x) (hu : x ≤ 1) :
    run p a b x ≤ save p b s ∨ run p a b x ≤ run p a b 1 := by
  have loss := Rat.mul_nonneg hp hs
  unfold run save
  by_cases h : (1-p)*b ≤ a
  · have h1 := Rat.mul_nonneg (show 0 ≤ 1-x by grind)
        (show 0 ≤ a-(1-p)*b by grind)
    grind
  · have h2 := Rat.mul_nonneg hx (show 0 ≤ (1-p)*b-a by grind)
    grind

-- Values after tomorrow with k-2, k-1, k coupons respectively.
theorem stack (p a b u v w : Rat) :
    (1-p)*(b+v)+p*(b+w) ≤ a+(1-p)*(b+u)+p*(b+v) ↔
    (1-p)*(v-u)+p*(w-v) ≤ a := by grind

theorem moreTibo (p q b s : Rat) (h : p ≤ q) (g : s ≤ b) :
    (1-q)*b+q*s ≤ (1-p)*b+p*s := by
  have := Rat.mul_nonneg (show 0 ≤ q-p by grind) (show 0 ≤ b-s by grind)
  grind
#print axioms liquid
#print axioms bank
#print axioms noHedge
#print axioms stack
#print axioms moreTibo
end Tibo

theorem numericalEmergency :
    Tibo.run (26/170) 90 100 0 < Tibo.run (26/170) 90 100 1 ∧
    Tibo.run (26/170) 90 100 1 < Tibo.save (26/170) 100 50 := by
  unfold Tibo.run Tibo.save
  grind
#print axioms numericalEmergency

-- Waiting loses at most 10/17 anywhere in the sensitivity interval.
-- Redeeming loses 40/17 at its left endpoint.
theorem replicationCrisis (p : Rat) (lo : 26/170 ≤ p) (hi : p ≤ 36/170) :
    Tibo.run p 90 100 0 < Tibo.run p 90 100 1 ∧
    Tibo.run p 90 100 1 - Tibo.save p 100 50 ≤ 10/17 ∧
    Tibo.save (26/170) 100 50 - Tibo.run (26/170) 90 100 1 = 40/17 ∧
    Tibo.run (36/170) 90 100 1 - Tibo.save (36/170) 100 50 = 10/17 := by
  unfold Tibo.run Tibo.save
  grind
#print axioms replicationCrisis

-- a is the total benefit of a fixed job costing q of a tank.
def job (p a b q : Rat) := a + (1-p)*(1-q)*b + p*b
theorem jobLiquid (p a b q : Rat) :
    b ≤ job p a b q ↔ (1-p)*q*b ≤ a := by
  unfold job
  grind
theorem jobBank (p a b s q : Rat) :
    Tibo.save p b s ≤ job p a b q ↔ (1-p)*q*b + p*s ≤ a := by
  unfold job Tibo.save
  grind
theorem reversal (p r b s q : Rat) (h : p ≤ r) (g : q*b ≤ s) :
    (1-p)*q*b+p*s ≤ (1-r)*q*b+r*s := by
  have := Rat.mul_nonneg (show 0 ≤ r-p by grind) (show 0 ≤ s-q*b by grind)
  grind
theorem codeReview (p : Rat) (lo : 26/170 ≤ p) :
    120 < job p 25 120 (1/5) ∧ job p 25 120 (1/5) < Tibo.save p 120 40 := by
  unfold job Tibo.save
  grind
#print axioms jobLiquid
#print axioms jobBank
#print axioms reversal
#print axioms codeReview
