# pr-educational-body Quality Assurance

Adversarial validation for any agent. Assume competent production and normal review; attack residual false confidence without inventing new requirements.

## QA criteria

Critic hides the diff/commit list and asks whether the body would cause a cold reviewer to inspect the right risks; then compare every material claim with the actual branch. Probe invented motive, omitted breaking/migration/security change, verification theater, and a body generated mechanically from commit titles.

Try to falsify the impact level: a one-line permission predicate, an apparently
compatible additive interface with an undisclosed consumer constraint, a
migration whose happy-path test cannot establish downgrade safety, or a broad
mechanical change with genuinely bounded effects. Look for correlated effects
hidden by a plausible single-dimension label, unknowns presented as unaffected,
and risk dilution by averaging. Trace the highest-impact claim to evidence
independently of the author's labels. Ask whether following the review pointers
would actually expose the consequential failure.

Block when the PR body materially misrepresents scope/risk/verification in a way that can mislead review or release decisions. Missing prose polish is non-blocking.

## QA depth

Increase depth with independently established consequence, uncertainty, cross-boundary effects and evidence complexity. File/commit count is a possible inspection cost, not a proxy for impact or justification for unnecessary process.
