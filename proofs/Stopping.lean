import Std

namespace WaitingForTibo

structure State where
  age : Nat
  clock : Nat
  stock : Nat
  bank : Nat

structure World where
  duration : Nat
  restart : Bool
  chance : Nat → Rat
  valid : ∀ a, 0 ≤ chance a ∧ chance a ≤ 1

-- Ineligible requests are ignored. Ready work consumes one slot whenever possible.
def eligible (s : State) : Bool := s.stock == 0 && s.bank > 0

def reward (s : State) (request : Bool) : Rat :=
  if s.stock > 0 || (eligible s && request) then 1 else 0

def step (w : World) (s : State) (request shock : Bool) : State :=
  let use := eligible s && request
  let clock := if use && w.restart then 7 else s.clock
  let stock := if use then w.duration else s.stock
  { age := if shock then 0 else s.age + 1
    clock := if clock == 1 || (shock && w.restart) then 7 else clock - 1
    stock := if shock || clock == 1 then w.duration else stock - 1
    bank := if use then s.bank - 1 else s.bank }

def mix (p x y : Rat) := p*x+(1-p)*y

theorem monotoneMix {p x y a b : Rat} (hp : 0 ≤ p ∧ p ≤ 1)
    (hx : x ≤ a) (hy : y ≤ b) : mix p x y ≤ mix p a b := by
  have := Rat.mul_nonneg hp.1 (show 0 ≤ a-x by grind)
  have := Rat.mul_nonneg (show 0 ≤ 1-p by grind) (show 0 ≤ b-y by grind)
  unfold mix
  grind

-- An arbitrary deterministic policy may branch on every future refill observation.
inductive Policy : Nat → Type
  | done : Policy 0
  | act {n : Nat} : Bool → Policy n → Policy n → Policy (n+1)

def score (w : World) (s : State) : {n : Nat} → Policy n → Rat
  | _, .done => 0
  | _, .act u yes no => reward s u + mix (w.chance s.age)
      (score w (step w s u true) yes) (score w (step w s u false) no)

def future (w : World) (s : State) (v : State → Rat) (u : Bool) :=
  mix (w.chance s.age) (v (step w s u true)) (v (step w s u false))

def q (w : World) (s : State) (v : State → Rat) (u : Bool) :=
  reward s u + future w s v u

def choose (w : World) (s : State) (v : State → Rat) : Bool :=
  if q w s v false ≤ q w s v true then true else false

def value (w : World) : Nat → State → Rat
  | 0, _ => 0
  | n+1, s => q w s (value w n) (choose w s (value w n))

def optimal (w : World) : (n : Nat) → State → Policy n
  | 0, _ => .done
  | n+1, s =>
    let u := choose w s (value w n)
    .act u (optimal w n (step w s u true)) (optimal w n (step w s u false))

theorem attains (w : World) (n : Nat) (s : State) :
    score w s (optimal w n s) = value w n s := by
  induction n generalizing s with
  | zero => rfl
  | succ n ih => simp only [optimal, score, ih, value, q, future]

theorem upperBound (w : World) {n : Nat} (s : State) (π : Policy n) :
    score w s π ≤ value w n s := by
  induction π generalizing s with
  | done => exact Rat.le_refl
  | @act n u yes no ihy ihn =>
    have h := monotoneMix (w.valid s.age) (ihy (step w s u true)) (ihn (step w s u false))
    have bound : q w s (value w n) u ≤ q w s (value w n) (choose w s (value w n)) := by
      unfold choose
      split <;> cases u <;> grind
    rw [score, value]
    unfold q future at *
    grind

theorem globallyOptimal (w : World) {n : Nat} (s : State) (π : Policy n) :
    score w s π ≤ score w s (optimal w n s) := by
  rw [attains]
  exact upperBound w s π

def price (w : World) (n : Nat) (s : State) :=
  future w s (value w n) false - future w s (value w n) true

-- n is the number of days AFTER today. Equality favors working today.
theorem oneDayRule (w : World) (n : Nat) (s : State) (e : eligible s = true) :
    choose w s (value w n) = true ↔ price w n s ≤ 1 := by
  have hs : s.stock = 0 := by simp [eligible] at e; exact e.1
  simp [choose, q, reward, hs, e, price]
  grind


-- Both actions lead to a full meter tomorrow. Only the bank differs.
def afterRefresh (w : World) (s : State) (shock : Bool) (k : Nat) : State :=
  ⟨if shock then 0 else s.age+1, 7, w.duration, k⟩

def marginal (w : World) (n : Nat) (s : State) (shock : Bool) :=
  value w n (afterRefresh w s shock s.bank) -
  value w n (afterRefresh w s shock (s.bank-1))

theorem eveOfRefresh (w : World) (n : Nat) (s : State)
    (fixed : w.restart = false) (last : s.clock = 1) (e : eligible s = true) :
    choose w s (value w n) = true ↔
    mix (w.chance s.age) (marginal w n s true) (marginal w n s false) ≤ 1 := by
  rw [oneDayRule w n s e]
  simp only [price, future, step, marginal, afterRefresh, e, fixed, last, mix]
  simp
  grind

#print axioms eveOfRefresh

#print axioms globallyOptimal
#print axioms oneDayRule
end WaitingForTibo
