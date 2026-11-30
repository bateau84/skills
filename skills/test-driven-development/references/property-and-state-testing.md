# Property and state-sequence testing

Use this method when a domain guarantee spans many values or operation histories.
It extends example-based TDD; it does not require a property-testing framework.

## Select the property and oracle

Write the accepted rule before the generator. Identify what must hold, for which
states/inputs, at which observable boundary, and under which assumptions. For
example: active reservations never exceed the tenant's quota; a rejected
reservation leaves the active set unchanged; a valid request within quota can
succeed. These are separate properties.

Choose an oracle simpler than the implementation. It can be an independently
derived arithmetic rule, a small transition table, trusted known answers, or a
reference model with different structure. A second copy of the production
predicate can preserve the same mistake. Review the oracle against accepted
meaning, not implementation output.

## Explore the histories that matter

For the reservation example, a small model can track a tenant's quota and a map
of active request keys to quantities. Exercise actions such as reserve, repeat,
conflicting reuse and release only when the accepted product has those operations.
Compare observable results and state with the model after each relevant step.

- Include boundary quantities, multiple identities and meaningful order changes.
- Include invalid attempts deliberately. A generator that invokes `consume`
  only for active reservations cannot establish rejection after release.
- Keep legitimate setup separate from the operation being challenged. A
  framework precondition may select a setup, but must not filter away the
  forbidden action whose rejection the test claims to prove.
- Assert absence of forbidden effects as well as an error result. A returned
  denial after the write is still a violation of a no-change-on-rejection rule.
- Include a successful path. "The invariant never fails" is weak evidence when
  every request is rejected or the triggering state is unreachable.

A sequential reference model describes allowed observations. It does not make
the implementation's checks atomic. For concurrency, control a meaningful
schedule with barriers or use suitable concurrent-history testing. For example,
let two requests observe spare quota before either commits, then observe the
combined result. If calls overlap, judge whether the full history admits an
ordering allowed by the contract; overlap alone does not prove a violation.
Exercise the real shared owner or storage boundary when the guarantee depends
on it. A fake database cannot establish the deployed database's isolation.

## Make failures reusable

When an input or trace fails, reduce irrelevant values and actions while
preserving the violation. Retain a minimal replay case. Record the seed or
explicit schedule, test/tool revision, relevant configuration and bounds needed
to reproduce it. Avoid treating a seed alone as portable across tool changes.
Restore the agreed initial state between independent trials.

Challenge the test with a plausible defect: remove the check at commit, compare
only an object ID instead of its accepted revision, or return denial after a
write. Establish that the assertion detects the defect through the behavior
under proof. Treat setup errors, non-discriminating assertions and shared
oracle mistakes separately from product failures.

Stop after the named risk has adequate protection. More generated cases do not
repair an incorrect oracle. A bounded search or passing sample leaves its
unexplored values, schedules and environment assumptions unproved; retain the
real integration checks needed by the claim.

## Basis

[Hypothesis stateful testing](https://hypothesis.readthedocs.io/en/latest/stateful.html)
demonstrates generated action sequences and model comparison, while noting that
simpler generated tests can be enough. [John Hughes's industrial QuickCheck
experience report](https://research.chalmers.se/en/publication/232550) describes
stateful acceptance testing and race detection. These support the techniques;
they do not establish a universal framework, sample count or measured benefit
for a particular project's suite.
