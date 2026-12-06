# grafana-infrastructure-monitoring Quality Assurance

Adversarial validation for any agent. Assume competent production and normal review; attack residual false confidence without inventing new requirements.

## QA criteria

Challenge a healthy-looking aggregate with one missing target and another collected twice. Check target identity and the distinct samples at the destination. For HA collectors, verify that replica failover preserves coverage and that simultaneous collection does not double counts. For provisioning changes, probe applicable partial applies, provider timeouts after remote success, concurrent operators, region or zone loss, quota exhaustion, drift and rollback or replacement of stateful resources.

Block when accepted availability/data/security/authority guarantees can be violated, irreversible destruction/migration lacks controlled path, or target/state identity is ambiguous. Cost/style optimization is proportional unless tied to an accepted budget/SLO.

## QA depth

Increase depth with destructive/stateful changes, IAM/secrets/network perimeter, cross-region/AZ design, control-plane eventual consistency, shared state/automation, cost blast radius, and rollback difficulty.
