# Quota reservation review

**The proposal does not satisfy the accepted contract.** Authorization, duplicate handling, and quota accounting must be decided together with the reservation mutation. The current `prepare` / `commit` split lets later writes rely on facts that are no longer true, and `commit` treats an ordinary data object as permission to write.

The smallest adequate correction is one authoritative reservation operation, serialized with changes to the grants it consults. The accepted single-process, in-memory boundary permits a shared mutex or an equivalent serialized state owner. No new policy engine, ontology service, persistence layer, or distributed coordination is needed.

## Scope and evidence

This is a static review of `task.md`, using the accepted-meaning, counterexample, invariant, and progress checks from `skills/behavioral-spec/SKILL.md`, with the small-interface and honest-verification principles from `skills/software-engineering/SKILL.md`. These are the only three input files read. No implementation, test files, runtime, external sources, or other workspace material were inspected.

The three passing tests are **reported by the task**, not independently observed. The sequences below are reasoning counterexamples, not executed tests. No code was implemented, dependencies installed, pseudocode executed, or service run. Durability, restart recovery, and distributed workers are explicitly outside the accepted scope. Ordinary type/schema validation and well-formed dictionary accesses are accepted premises; this review does not invent type or indexing defects.

## Findings

### 1. Authorization is stale at commit, and a plan is not authority

**Evidence:** `prepare` checks `grants[authenticated_principal, tenant]`; `commit` receives no authenticated principal and writes without consulting the grants registry. Plans may wait while revocation occurs, and `Plan` is constructible. These facts conflict with authorization at the atomic reservation operation. [Source: `task.md`, authorization clause, pseudocode, and queue/plan premises.]

A concrete failure sequence is:

1. Principal P is authorized for tenant T and prepares a positive reservation within quota.
2. The service revokes P's grant for T.
3. The queued plan commits, creating and returning a reservation despite the completed revocation.

A caller can also construct `Plan(T, key, positive_quantity)` without a successful `prepare`; the shown `commit` has no way to distinguish it. This bypass does not require malformed types or a nonpositive quantity. It can target an unauthorized tenant or bypass the quota check.

**Correction:** Obtain the principal from trusted authentication context and check the service-owned grant at the definitive operation. A tenant in a request or plan identifies the requested target; it does not establish authority. If queueing remains, preserve the authenticated principal in service-controlled request context and recheck its current grant when executing. Making a plan opaque or immutable alone would not repair stale authorization or stale quota checks.

### 2. Concurrent or delayed plans can exceed the tenant quota

**Evidence:** The sum and quota check occur in `prepare`, while the insertion occurs later in `commit` without revalidation. [Source: `task.md`, quota clause and pseudocode.]

For tenant T with quota 10 and no reservations, prepare key A for 6, then prepare key B for 6 before either commit. Both see usage 0 and pass. Commit both plans: active usage becomes 12. The sequence is possible even if individual dictionary operations are atomic and commits execute one at a time.

**Correction:** Serialize the current usage check and insertion as one state transition. Locking only preparation, or locking an unconditional commit, is insufficient. The same synchronization must cover every writer that can change the facts being relied on. Grants revocation must participate too; otherwise a lock around reservations alone leaves finding 1 open. If any existing quota or active-reservation mutation paths exist, inspect and coordinate those paths without inventing new lifecycle behavior.

### 3. Reused keys neither enforce conflicts nor preserve the original reservation

**Evidence:** The existing-key branch returns the stored reservation without comparing quantities. `commit` always constructs and assigns a new `Reservation`. [Source: `task.md`, tenant-scoped idempotency clause and pseudocode.]

- **Sequential conflict:** Reserve `(T, K)` for 2. A later authorized `prepare(T, K, 3)` returns the quantity-2 result instead of a conflict.
- **Concurrent conflict:** Prepare `(T, K, 2)` and `(T, K, 3)` before either commit. Both commits report success; the second overwrites the first instead of conflicting.
- **Repeated execution:** Commit the same plan twice. Each call constructs another reservation and replaces the stored object. One final dictionary entry does not prove that only one reservation was created or that the original result was preserved.

**Correction:** After current authorization succeeds, check the tenant-scoped key inside the same atomic operation. Return the original result if the quantity matches; report a conflict without mutation if it differs. Only an absent key may proceed to quota admission and creation. Keep authorization before any existing-result return so a revoked principal cannot retrieve through this operation.

## Smallest adequate correction plan

1. **Put the capability behind one service-owned entry point.** Use a single reservation operation taking trusted authenticated context plus the requested tenant, key, and quantity. Remove the unchecked plan-commit path, or make every retained execution path invoke the same definitive operation. Preparation may provide an early check, but its success cannot authorize a later write or guarantee admission.
2. **Use one coherent synchronization boundary.** A shared process-local mutex is sufficient for the stated scope and is a proposed implementation choice, not an additional product requirement. Reservation operations and grants updates must use it. More granular locking is unnecessary to correct the demonstrated failures.
3. **Perform the definitive checks and transition in this order:** validate the positive integer quantity under the existing schema rules; verify the current grant; resolve an existing `(tenant, key)` as replay or conflict; otherwise calculate current active usage and enforce quota; construct the new reservation/result; publish it once and return that result. The state-dependent checks and publication must remain in the same critical section. Replay must precede new quota admission, so repeating a successful request still works when that reservation has filled the quota.
4. **Preserve failure atomicity.** Authorization denial, invalid quantity, conflict, and quota rejection must leave reservation state unchanged. Finish any ordinary fallible construction before publication; do not add a second state update or a later failure-producing step without handling its effect on this guarantee. The shown `prepare` rejection paths already perform no writes; the review does not claim an observed partial-failure bug in those paths.
5. **Update the existing tests through the authoritative entry point.** Add the discriminating cases below and inspect any remaining callers for bypasses. Do not retain a callable unchecked commit merely because the new path is correct.

Starting with compliant state, this transition preserves quota because each new insertion uses the current total and checks `used + quantity <= quota` before publishing. Duplicate requests do not increase usage, conflicting requests do not overwrite, and rejected requests do not mutate reservations. Coordinated grants updates establish whether reservation or revocation happened first. An authorized, valid new request with enough current capacity reaches insertion, preserving the required useful capability.

This does not promise unconditional success during contention or after revocation. An operation that takes effect before a concurrent revocation can succeed, even if its response is delivered later; an operation ordered after revocation must fail. Revocation does not retroactively undo a previously authorized reservation under this contract.

## Concrete verification cases

Run these against the eventual implementation. Capture reservation state before and after rejected operations and compare it, including existing stored results. Use controlled barriers or scheduling for race cases; timing sleeps and final entry counts alone are weak evidence.

| Case | Setup and action | Required observation |
| --- | --- | --- |
| Useful success and exact quota | Authorized P, T quota 10, current usage 4. Reserve a new key for 6. Then try another new key for 1. | First call succeeds exactly once and usage reaches 10. Second call rejects with reservation state unchanged. This also defeats a reject-all implementation. |
| Invalid quantity | Through the definitive operation, submit zero and a negative integer. Confirm noninteger rejection at the existing schema boundary. | Rejection with no reservation mutation. The noninteger case verifies the stated validation premise rather than alleging it is absent. |
| Current authorization, including replay | Store a reservation for T, then revoke P. As P, request both a new key and the existing key with the original quantity. | Both calls deny access without returning the stored result or changing reservations. |
| Queued revocation | Admit a request to the local queue while P is authorized; complete revocation before its definitive reservation operation begins. | Execution denies access and creates nothing. Test both orderings of a separately controlled reservation/revocation race to establish the shared ordering boundary. |
| Competing new keys | T quota 10, usage 0; run two overlapping requests for distinct keys, each quantity 6. | One succeeds and one rejects for quota; final usage is 6. Neither ordering may produce usage 12. |
| Same-key conflict | Reserve `(T, K, 2)`, then request `(T, K, 3)`. Separately race these quantities from an empty state with sufficient quota. | Sequential request conflicts without changing the original. Concurrently, one quantity wins and the other conflicts; the winner remains stored. |
| Same-key replay | Sequentially repeat and concurrently submit `(T, K, 6)`, with quota 6, including a second principal currently authorized for T. Repeat queued execution if supported. | Every authorized successful replay returns the original result; exactly one reservation is created and usage remains 6. A full quota does not reject the replay. Check creation/replacement evidence, not just final map size; the key is tenant-scoped, not principal-scoped. |
| Tenant isolation | Authorize P for T1 and T2; use the same key with different quantities within each tenant's quota. | Both reservations succeed independently. Results, conflict checks, and quota accounting remain tenant-scoped. |
| Constructed-plan bypass | Inspect every retained mutation entry point. If any accepts a constructed plan, try an unauthorized target and, separately, an authorized over-quota request through that entry. | No entry treats plan construction as authorization or admission. Requests deny/reject unchanged, or the obsolete entry no longer exists and callers use the definitive operation. |
| Failure boundary | Exercise the denial, conflict, invalid-quantity, and quota failures above. If the chosen implementation adds ordinary fallible work, induce that failure before publication. | Full reservation state is unchanged on failure. Inspection confirms that successful publication cannot subsequently be reported as a failed reservation by an added ordinary step. Process crashes and restart recovery remain excluded. |

No global fairness policy, response-time target, new authentication system, reservation release policy, or quota-reduction policy is necessary to settle the demonstrated defects. If implementation reveals an existing mutation path relevant to these guarantees, inspect that path as part of the correction rather than assuming it is safe.

## Completion status

**The bounded review is complete; the implementation remains uncorrected and unverified.** The accepted contract supplies enough authority for the correction above. Its adequacy is supported by the concrete counterexamples and state-transition argument, while runtime correctness requires the actual code and the targeted verification cases. The task's three reported passing tests do not establish concurrency safety, revocation ordering, conflict handling, or replay preservation.

## Skills used

- **behavioral-spec:** accepted authority, applicable behavior lenses, obstacles, invariants and progress, and bounded counterexample checks.
- **software-engineering:** a small outcome-oriented boundary, the smallest complete correction, and honest separation of proposed checks from observed evidence. Its implementation workflow was not performed.
