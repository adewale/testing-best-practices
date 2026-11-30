# Correctness by Construction

Read this when the project uses a typed language (Rust, TypeScript, OCaml,
Haskell, Scala, modern Kotlin/Swift, Go with newtype wrappers, Python with
strict dataclasses/Pydantic) **or** when an Assess-mode audit reveals the
same invariant being checked at several layers, status enums duplicated
across layers, loose strings flowing through the whole system, catch-all
retries, silent fallbacks, or post-hoc sanitizer patches.

Give the invariant an owner that can enforce it at construction and preserve
it through mutation. Inspect normal creation, updates, imports and persisted
values. For a property that depends on the order of operations, follow the
transition through the real entry points. [State-machine audit](state-machine-audit.md)

Ward Cunningham's CHECKS pattern language is the pragmatic version of this rule: use Whole Values for domain quantities, defer validation until a specific action needs it, echo back the system's interpretation, and make summarized values auditable back to their source. For tests, this means concentrating validation tests at boundary parsers and action-specific choke points instead of repeating identical rejection tests throughout the typed interior.

---

## The two slogans, one idea

| Author / community | Slogan |
|---|---|
| Dijkstra | "The programmer's task is not to write a program but to derive it from the specification." Weakest-precondition calculus. |
| Hoare | `{P} S {Q}` — establish an invariant, prove the postcondition holds. |
| Bertrand Meyer | Design by Contract: preconditions, postconditions, class invariants. |
| Praxis / SPARK Ada | Industrial "Correctness by Construction" — eliminate errors before testing. |
| seL4 | Full functional-correctness proof from C implementation up to abstract spec. |
| Yaron Minsky | "Make illegal states unrepresentable." |
| Alexis King | "Parse, don't validate." |
| LangSec | "Full input recognition before processing." |

Writing the invariant down makes it possible to ask which operations preserve
it. A formal proof discharges obligations against a specification. Generated
tests can find a counterexample within the inputs and operations they exercise.

---

## When repeated checks suggest a missing owner

Look for a common failure behind repeated internal checks.

- **Repeated validation everywhere.** Controller checks `user_id != null`,
  service checks again, repository checks again, SQL has `WHERE … IS NOT
  NULL`. Trace which writers can bypass the controller. A database constraint
  can protect writes from a second service or an older client.
- **Loose strings passed through the whole system.** `def send_email(addr:
  str)` re-parsed at every call site instead of carrying an `EmailAddress`
  type from the boundary inward.
- **Status enums duplicated across layers.** `OrderStatus` re-declared in
  the API DTO, the service, the repo, and the UI — each variant has to be
  mapped four times, every transition needs four tests, and adding a state
  silently misses one of the layers.
- **Catch-all retries.** `for _ in range(3): try ... except Exception: ...`
  hides a real failure inside an opaque retry loop instead of distinguishing
  retryable from non-retryable failures in the type.
- **Silent fallback behavior.** `get_user(id) or default_user()` hides the
  fact that the lookup failed; the postcondition "the returned user matches
  the request" is silently violated.
- **Post-hoc sanitizer patches.** A regex added "after the fact" to strip a
  bad character that never should have been representable in the first
  place.
- **Runtime guards instead of state machines / types / schema constraints.**
  `if order.status == "paid" and order.items: ...` is a state-machine
  transition expressed as ad-hoc if-statements; the model permits
  `Paid + empty items`, so every consumer must check.

For each candidate, name the precise failure and the caller that could cause
it. A type, smart constructor, sealed enum or schema constraint can own a
shared invariant. Before consolidating a check or test, establish which
trusted construction paths use that owner and which failures its tests catch.

When several outputs describe the same result, construct them from one owned
calculation: a chart and its totals, MIDI notes and their channel assignments,
or an experiment's selected repeat and its summaries. Keep test expectations
independent. Reading the expected pitch from the production drum map, or
reselecting the expected repeat with the same reducer, can repeat the fault.

## Independent failure boundaries

Defense-in-depth can preserve one promise across independent failures. An
application tenant check and database row-level security can protect the
same rows against the same actor even if one policy is misconfigured.
Identify which failure each layer can survive.

- **Hostile input.** Untrusted bytes from network/users; the boundary parser
  is one layer, schema validation is another, runtime sanitization at the
  output is another.
- **Auth / security boundaries.** Authentication, authorization, tenancy
  isolation, audit logging — each defends against a distinct attack class.
- **SSRF / XSS / injection / secrets.** Output escaping, parameterized
  queries, content-security policy, secret-rotation, allowlists — the
  controls compose because they cover orthogonal vectors.
- **External system failure.** Timeouts, retries, circuit breakers, and
  fallbacks each handle a *different* downstream-failure regime.
- **Rate limits.** Application-level + edge + per-tenant limits each catch
  abuse the others miss.
- **Retries.** Idempotency keys + bounded retry + jittered backoff + dead-
  letter queue each guard a distinct failure path.
- **Observability.** Logs, metrics, traces, alerts — independent signals so
  one failure mode doesn't blind you to another.
- **Recovery and forensics.** Backups, replay logs, immutable audit trails —
  defenses against catastrophic loss and against tampering, respectively.

To assess duplication, trace which writers, trust boundaries and faults
each layer covers. Identical-looking predicates can serve independent owners.

---

## Testing the invariant and its enforcement

### A. Exercise postconditions

A property test can generate inputs satisfying the precondition and check
the postcondition on each result. Include known-valid inputs so that a
parser that rejects everything fails.

```python
@given(st.text())
def test_accepted_emails_round_trip(s):
    addr = EmailAddress.parse(s)
    if addr is None:
        return                                  # pre-condition not met
    assert "@" in addr.value                    # post-condition
    assert len(addr.value) <= 254
    assert addr == EmailAddress.parse(addr.value)  # idempotent


def test_known_valid_address_is_accepted():
    assert EmailAddress.parse("reader@example.org").value == "reader@example.org"
```

```python
@given(orders())
def test_order_state_machine_invariant(order):
    # Class invariant: a Paid order has at least one item.
    if order.status is OrderStatus.PAID:
        assert len(order.items) >= 1
    # Postcondition of cancel(): status becomes CANCELLED, items unchanged.
    cancelled = order.cancel()
    assert cancelled.status is OrderStatus.CANCELLED
    assert cancelled.items == order.items
```

Derive the expected behavior from the contract. If cancellation changes which
item mutations are allowed, include that transition in the generator.

### B. Tests that *reveal invalid states the model still permits*

This is the adversarial twin. Your type or schema *claims* certain states
are impossible. Test that claim by trying to reach them. If you can, the
model is incomplete — fix the model, not the test.

Try constructors, supported zero values, unchecked deserialization, mutations
through a retained input reference, and transitions arriving after a retry.
A test that expects rejection should fail when the constructor accepts the
forbidden state. Keep that red witness and repair the owner when in scope.

```python
def test_order_model_forbids_paid_empty():
    """The public Order constructor rejects an empty paid order."""
    with pytest.raises((ValueError, TypeError)):
        Order(status=OrderStatus.PAID, items=[])
    # If this test passes by raising, the invariant is in the constructor.
    # If it fails because Order(...) returns successfully, the type is
    # too loose — fix Order to reject this state.
```

```rust
#[test]
fn user_id_zero_is_unrepresentable() {
    // We claim UserId cannot wrap 0. Try to make one and assert it fails.
    assert!(UserId::new(0).is_none());
    // Returning Some would fail this assertion.
}
```

For larger state spaces, use exhaustive enumeration (small enums,
booleans, short tuples) or property-based testing with shrinking:

```python
# Sample status and item count. Enumerate the finite product explicitly if needed.
@given(st.from_type(OrderStatus), st.integers(min_value=0, max_value=3))
def test_no_invalid_state_is_constructible(status, n):
    items = [Item("x") for _ in range(n)]
    invalid = (status is OrderStatus.PAID and n == 0)
    if invalid:
        with pytest.raises((ValueError, TypeError)):
            Order(status=status, items=items)
    else:
        Order(status=status, items=items)            # must succeed
```

When this test fails by *not* raising, you have found a hole in your model.
That is the entire point of the test.

Type A asks whether an operation preserved its promise for the inputs
exercised. Type B asks whether a particular construction path admitted a
forbidden state.

---

## Patterns by language

### TypeScript: branded types

```typescript
type EmailAddress = string & { readonly __brand: "EmailAddress" };

function parseEmail(raw: string): EmailAddress | null {
  if (!/^[^@\s]+@[^@\s]+\.[^@\s]+$/.test(raw)) return null;
  if (raw.length > 254) return null;
  return raw as EmailAddress;
}

function sendEmail(address: EmailAddress) { /* no check needed */ }
```

Tests:
- A property can check roundtrips of accepted values. Keep an accepted and a
  rejected example derived from the parser contract.
- TypeScript erases the brand. Typed callers following the parser can use it
  as an internal guarantee. JavaScript, `any`, assertions, and deserialized
  data can bypass it. Parse at each entry point exposed to those callers.

### Rust: newtype with private constructor

```rust
pub struct UserId(u64);

impl UserId {
    pub fn new(raw: u64) -> Option<Self> {
        if raw == 0 { None } else { Some(UserId(raw)) }
    }
    pub fn value(&self) -> u64 { self.0 }
}
```

Tests:
- A generated test can assert that each accepted value round-trips the input.
- Two boundary examples are `UserId::new(0)` returning `None` and
  `UserId::new(u64::MAX)` returning `Some`. Safe clients outside the module
  must use its public constructors. Check the module's own constructors and
  deserialization paths when deciding where the invariant holds.

### Python collection ownership

```python
from collections.abc import Iterable
from dataclasses import dataclass
from typing import Generic, TypeVar

T = TypeVar("T")


@dataclass(frozen=True, init=False)
class NonEmptyList(Generic[T]):
    items: tuple[T, ...]

    def __init__(self, items: Iterable[T]) -> None:
        snapshot = tuple(items)
        if not snapshot:
            raise ValueError("NonEmptyList must have at least one item")
        object.__setattr__(self, "items", snapshot)

    @property
    def first(self) -> T:                # total — no Optional needed
        return self.items[0]
```

Construct from a list containing one item, clear the caller's list, and
read `first`. Also pass an empty iterator and expect `ValueError`. Checking
the snapshot protects membership for every supported iterable, including a
one-shot generator. Elements with mutable contents still need their own
ownership policy if their values participate in another invariant.

### Go: unexported field + constructor

```go
type Email struct{ s string }

func ParseEmail(raw string) (Email, error) { /* ... */ }
func (e Email) String() string { return e.s }
```

Tests:
- A: Table-driven test that for each supplied valid input, `ParseEmail` returns an
  `Email` whose `String()` round-trips.
- B: Both `var e pkg.Email` and `pkg.Email{}` create the zero value outside
  the package. Private fields prevent assigning their values in an external
  composite literal. Give the zero value a defined meaning or exercise how
  the public operation rejects it.

---

## Reviewing tests after lifting an invariant

Identify the contract exercised by an apparent duplicate. Check all callers,
including persisted data written by older versions. Compare the old test and
the proposed keeper under a credible fault, such as weakening the parser,
discarding a failure during publication, or retaining a mutable input. Judge
any coverage change by the behavior that would escape. Keep evidence for
independent failures and any distinct observable behavior. [Test audit](test-audit.md)

## Tests organized by trust boundary

| Boundary | Test | Why |
|---|---|---|
| HTTP body → DTO | Parser test (PBT) + contract test | Wire format is untyped |
| File / config → struct | Parser test + golden file | Disk is untyped |
| External API response → object | VCR cassette + parser test | Provider can change shape |
| DB row → entity | Repository test | Schema can drift from code |
| User input → form | Parser test + property test | Untrusted by definition |
| IPC / queue message → event | Consumer contract test | Cross-process boundary |

---

## Interaction with the rest of this skill

| Skill rule | How correctness-by-construction sharpens it |
|---|---|
| Real objects > fakes > stubs > mocks | An owned typed boundary reduces internal protocol copies; external behavior still needs independent contract proof |
| PBT "valid-or-absent" pattern | This *is* parse-don't-validate as a test invariant (test type A) |
| Test data builders express intent | Best builders make illegal test data unconstructible (test type B applied to fixtures) |
| No unconditional skips | Exercise the claimed unreachable branch through supported construction and mutation paths |
| No "not empty" assertions | A precise return type makes the assertion structural, not defensive |
| Coverage as informational | Inspect the observable behavior and faults covered by the keeper |

---

## Sources

- E. W. Dijkstra, *A Discipline of Programming* (1976) — weakest-precondition calculus, deriving programs from specifications
- C. A. R. Hoare, "An Axiomatic Basis for Computer Programming" (1969) — `{P} S {Q}`
- Bertrand Meyer, *Object-Oriented Software Construction* (1988/1997) — Design by Contract; Eiffel's preconditions, postconditions, invariants. ([Eiffel.com — Design by Contract](https://www.eiffel.com/values/design-by-contract/))
- Praxis / Altran, [Correctness by Construction (Chapman & Amey)](https://samate.nist.gov/SSATTM_Content/papers/Correctness%20by%20Construction%20-%20Chapman.pdf) and the SPARK Ada toolchain — industrial track record since 1990, used at DO-178B level A and Common Criteria EAL5+. The Tokeneer NSA project is the open case study.
- Klein et al., [seL4: Formal Verification of an OS Kernel (SOSP 2009)](https://www.sigops.org/s/conferences/sosp/2009/papers/klein-sosp09.pdf) — full functional-correctness proof of a microkernel, ~200K lines of Isabelle/HOL proof for ~8.7K lines of C
- Yaron Minsky, [Make Illegal States Unrepresentable](https://blog.janestreet.com/effective-ml-revisited/)
- Alexis King, [Parse, don't validate](https://lexi-lambda.github.io/blog/2019/11/05/parse-don-t-validate/)
- LangSec, [The Seven Turrets of Babel](https://langsec.org/papers/langsec-cwes-secdev2016.pdf) — full input recognition before processing; shotgun-parsing antipattern
- NIST SP 800-39 / SP 800-53 PL-8(1) — defense-in-depth as coordinated, mutually reinforcing controls across architectural layers ([CSRC glossary](https://csrc.nist.gov/glossary/term/defense_in_depth))
- NIST SP 800-82 — defense-in-depth applied to operational technology / ICS
- [Defence in depth (military doctrine, Wikipedia)](https://en.wikipedia.org/wiki/Defence_in_depth) — Roman/Byzantine origin; the strategy is to *delay* the attacker, not to redundantly verify a friendly signal
