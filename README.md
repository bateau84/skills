# Portable Agent Skills

Reusable engineering, design, product, and documentation guidance for any AI agent or human practitioner. No plugin, agent hierarchy, orchestration framework, or MCP server is required to use the library.

## License and provenance

Original contributions are available under the [Apache License, Version 2.0](LICENSE),
to the extent their authors have rights to license them. Third-party materials
retain their original copyright and applicable licensing obligations.
See [NOTICE](NOTICE) and [LICENSING.md](LICENSING.md) for confirmed attribution,
including the Anthropic-derived `mcp-builder` skill.

## Use a skill

1. Browse [`skills/`](skills/) and select the smallest set relevant to the task.
2. Read the selected directory's `SKILL.md`, or load it through your agent's native skill loader when available.
3. Resolve `references/`, `scripts/`, and other relative paths from that skill's directory. Bare skill names refer to siblings in this library; use ordinary file reads if no loader is available.
4. For review or adversarial validation, optionally read `ASSESSMENT.md` or `QA.md` in the same directory.

Copy a complete skill directory when installing elsewhere so its references and bundled resources travel with it. Installation paths and discovery conventions depend on the host; the content can also be read directly without installation.

Skills provide methodology. The user's request, host instructions, repository conventions, and actual tool permissions determine scope and execution. Terms such as designer, reviewer, or implementer describe activities, not required agents. Artifact templates and example paths can be adapted to local conventions.

Some technical skills explain particular external tools or services. Those dependencies apply only when using that integration; check availability and use documented alternatives where provided. Evaluation files are scenario fixtures, not a required execution harness.

Browse [`skills/`](skills/) for the catalogue; see [LICENSING.md](LICENSING.md) for confirmed source lineage.

### Choose an investigation method

| What are you trying to establish? | Method | What the reader should come away with |
| --- | --- | --- |
| What approaches exist, and which evidence applies here? | [Domain research](skills/domain-research/SKILL.md) | A comparison whose sources, conditions and gaps are visible |
| Do these results from different sources describe the same thing? | [Evidence composition](skills/evidence-composition/SKILL.md) | A traceable match with each source's scope and any unresolved links |
| What does this version of the system do? | [Code analysis](skills/code-analysis/SKILL.md) | The path from entry to outcome and the conditions that select it |
| Why did this particular failure happen? | [Causal investigation](skills/causal-investigation/SKILL.md) | The explanation supported by a distinguishing observation, or the next check that could resolve it |
| What evidence supports this security safeguard? | [Security assessment](skills/security-assessment/SKILL.md) | A conclusion bounded to the systems, time period and effects examined |

A single assignment can change methods. A documented retry policy can explain what a client promises. Tracing the installed client shows which policy it selected. Diagnosing a duplicate job requires evidence about the particular delivery that produced it. Follow the question as it changes. The [research behind these methods](docs/investigation-methods.md) explains their evidence requirements and report designs.

Security assessment evaluates identified safeguards and security claims. It complements a broader authorized defensive security investigation, which must also account for previously unidentified weaknesses and unexamined surfaces. Passing the selected control assessments is not evidence of complete security coverage.

If the uncertainty is *which problem is worth solving*, start with [product discovery](skills/product-discovery/SKILL.md). For a measured latency or throughput question, use [performance](skills/performance/SKILL.md).

## Optional runnable evaluations

`bun run eval:list`, `bun run eval:validate`, and `bun run eval:harness-test` provide
provider-free maintainer checks. Explicitly selected live trials use
`bun run eval:live -- ...` with a chosen model and a pinned external runner plus
verified immutable local image. No eval tooling is required to load a skill.
Live runs print the run artifact directory at startup and completion and publish
the latest report at **[`EVAL-RESULTS.md`](EVAL-RESULTS.md)** beside this README.
Each `.skill-evals/<run-id>` (or explicit `--artifact-dir`) retains its own
`results.md` and detailed JSON history. Generated reports are private (0600),
gitignored operational output, not automatically committed.
Relative `--artifact-dir`/`--output` paths are repository-rooted, independent of
the caller's working directory. Report delivery failures remain exit 2 but show
any independently verified evaluation aggregate and retained manifest location.
Professional qualification interviews compare the same model with no role,
the current charter and optionally a candidate charter, independently of
specialist skills. See the [qualification run and report instructions](docs/evaluations.md#professional-qualification-interview-experimental).
Use existing skill evaluations and role × skill matrices separately.

Explicit role × skill matrix runs also generate a separate analytical Markdown
report per skill and case. The analyst defaults to the judge model (one additional
invocation per case), and `--no-report-inference` disables that extra call.
Use `--matrix-report <run-directory> --report-model provider/model` to interpret
an existing verified run without repeating target or judge calls.
See [evaluation setup, controls, evidence and exit semantics](docs/evaluations.md)
and [observed verification/gaps](docs/eval-verification.md). The historical
four-variant pilot remains a separate record, not a new Boolean-score run.

The [design evidence qualification](docs/qualification/index.md) covers cross-tool handoffs and their limits.

The [attention-engineering investigation](docs/attention-engineering.md) records
the focused communication-method changes, combined artifact exercises with the
agent charters, and limits on claims of effectiveness.
