# Applicability in response matrices

Use `idea/response-matrix-packet/v2` with the existing v1 fields plus a nonempty `dimensions` array per case. Author the policy before generating answers. Every dimension needs a unique lower-case slug in `name`, a self-contained `rule` and a `mode`.

- `required` contributes to the verdict and outcome score.
- `conditional` also requires a human-readable `condition` and a Boolean `applies` set by the author from scenario facts. It contributes only when true.
- `observational` records evidence without affecting the verdict or score.

The producer receives the original prompt. The judge grades all rules in one call without the policy labels. The host retains the raw judgment, applies the policy and reports every dimension. Scored dimensions follow the existing expectations, followed by unscored observations. Each scored dimension has the weight of one positive outcome. Existing expectations, prohibitions and traps always count. Compare named findings across scenarios with different denominators. Scores across rubric revisions are not directly comparable.

The packet bytes and expanded rubric are bound to run provenance. Retain the packet for reporting. V1 packets and ordinary skill cases keep their existing semantics.
