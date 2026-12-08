---
name: pr-educational-body
description: Create or update GitHub PRs with Conventional Commit-compliant titles and educational bodies that explain WHY the work was done. Use when opening or updating a PR, correcting a non-compliant PR title, replacing an empty or auto-generated body, or giving reviewers context beyond the diff. Not for commit messages (use git-commit-discipline), merge conflicts (use git-conflicts), code review, or CI/CD configuration.
license: MIT
metadata:
  author: Bateau
  version: "1.0.0"
---

# PR Educational Body

This skill governs both the PR title and its educational, human-readable body. Use `git-commit-discipline` for commits and `git-conflicts` for merge conflicts; use relevant assessment companions for code review.

> These section names mirror the commit format's teaching order by design — they serve the same purpose (explain WHY before WHAT) at the PR granularity. A PR synthesizes multiple commits into one narrative that stands alone for a cold reader.

**Persona:** You treat the PR body as the primary communication channel between the author and the reviewer — not as metadata to fill after the fact. A reviewer with zero context about the repo, the internal workflow, or the reasoning behind the changes should be able to read the PR body alone and understand _why_ the work was done, _what_ changed, and _how_ it was verified. The body is the map; the commits are the terrain.

## PR titles: required Conventional Commits format

**Every new or updated PR title must comply with Conventional Commits**, including trivial and draft PRs. This is a PR-level requirement; `git-commit-discipline` covers individual commit messages, not PR titles.

Apply this convention within the user's task and repository policy. If either explicitly requires another title, preserve that authority rather than silently replacing it with the skill's preference.

Use:

```text
<type>[optional scope][!]: <short description>
```

The type is required (`feat`, `fix`, `docs`, `refactor`, `test`, `chore`, etc., following the repository's type conventions). The scope in parentheses is optional. Use `!` before `:` for a breaking change; explain the impact and migration in the PR body. A colon, a space, and a meaningful non-empty description are required.

Examples:

```text
feat(auth): rotate refresh tokens
fix: avoid panic on empty input
docs(skills): require conventional PR titles
refactor(api)!: remove legacy request format
```

Titles like `Add refresh-token rotation`, `[WIP] auth changes`, and `fix - update parser` are not compliant. Do not prepend labels or ticket IDs outside the Conventional Commits structure.

Choose a title that summarizes the **whole PR**, not just its most recent commit. Before creating or updating a PR, verify the final title. When editing the body of an existing PR, correct its title too if needed; do not leave a non-compliant title unchanged. The guidance for small changes below affects only the body, not this requirement.

## 1. The two problems this skill solves

1. **Illegibility.** A PR body that is empty, auto-generated from commit titles, or a mechanical dump of the commit log leaves external reviewers reverse-engineering the reasoning from the diff alone. The body must explain _why_ — not just restate _what_.
2. **Duplication.** When the PR body repeats the commit messages verbatim, the reviewer reads the same information twice — once in the body, once in the commits. The PR body explains the whole; each commit explains its part. They should not overlap.

## 2. The synthesis workflow

The PR body is a teaching aid for a **cold reviewer**: someone who understands software but may know nothing about this repository, its terminology, or the history behind the branch.

The body must help that reader move through three stages:

```text
ORIENT      → Why does this PR exist?
UNDERSTAND  → What changes conceptually?
REVIEW      → Where should I look, and how was it verified?
```

Lead with the change's practical meaning and any decision the reviewer needs to make. Preserve the information needed to judge the outcome, material risks and evidence. Put detailed support behind precise references only when the body still makes those consequences understandable.

### Step 1 — Understand the complete diff

Read:

```bash
git log --oneline main..HEAD
git diff --stat main..HEAD
git diff main..HEAD
```

Use commits for historical intent and the diff for actual behavior. Neither is sufficient alone.

Use supplied excerpts and results when repository access is unavailable, and identify their source. Do not invent a prior incident, alternatives considered, deferred work, or test outcome to complete the template. Draft the supported parts and name the specific missing evidence. Example commands and placeholders are not verification; a proposed body is not a published PR.

### Step 2 — Identify the conceptual delta

Before writing sections or listing files, answer:

> **What can the system do, guarantee, express, or prevent after this PR that it could not before?**

Prefer a before/after formulation:

```text
Before:
<important limitation or behavior>

After:
<new behavior, guarantee, capability, or operating model>
```

If you cannot state the conceptual delta clearly, you do not yet understand the PR well enough to describe it.

### Assess impact independently of diff size

Classify the consequences of merging the complete PR across these independent
dimensions. Use the actual diff, affected consumers, accepted contracts and
available verification, not the author's intent, commit count or file count.

| Dimension | Small | Medium | High |
| --- | --- | --- | --- |
| Behaviour | Local, bounded correction | Scoped capability or changed workflow | Fundamental behaviour or system-wide guarantee |
| Architecture | Local implementation | Shared component or component interaction | System boundary, ownership or architectural invariant |
| Compatibility | Internal change; contracts preserved | Additive or bounded compatible interface change | Breaking consumer, protocol or persisted-format contract |
| Security | No material security effect | Security-relevant change within existing trust boundaries | Trust, authorization, isolation or sensitive-data exposure boundary |
| Operations | Negligible operational effect | Bounded deployment/configuration implications | Material availability, rollout or recovery risk |
| Data | No material data effect | Bounded storage or lifecycle change | Integrity, loss, irreversible migration or recovery risk |

These are qualitative anchors, not scores. Consider each dimension separately;
mark unaffected dimensions as such and distinguish them from unknown impact.
The overall level is the highest consequential dimension, never an average.
One changed authorization predicate can be High; a large mechanical rename
can be Small if its effects are demonstrably bounded. A breaking contract
remains High even when its implementation is simple.

Classify impact, not implementation effort, change desirability or the severity
of an already-discovered defect. Verification may bound uncertainty, but passing
tests alone do not make a changed authority boundary low impact. If material
impact cannot be established from available evidence, mark the assessment
provisional, identify the missing evidence and retain the highest credible
level pending clarification. Do not use the Small shortcut when consequential
impact remains unresolved. Do not invent unaffected guarantees or hypothetical
risks merely to fill the dimensions.

Use the classification to adapt the narrative and direct reviewer attention;
it is not a merge decision or a substitute for independent review. Reassess
when the diff or relevant evidence changes.

### Step 3 — Build the cold-reader mental model

Identify only the concepts the reader must understand to make sense of the diff.

Introduce repository-specific terminology **after** explaining the underlying concept.

Prefer:

> Requirements are linked to the implementation and tests that satisfy them, so reviewers can trace each promise to its evidence.

Over:

> Adds `satisfies`, `implements`, and `derived-from` relationship metadata.

For structural changes, a small diagram is often more educational than prose:

```text
Input
  → transformation
  → governing artifact
  → consumer
```

Use a diagram only when it reduces explanation.

### Step 4 — Group the implementation by concern

Group changes by the concerns the reviewer needs to understand; do not manufacture groups to fill a template.

Each item should answer both:

- what changed;
- why that change exists in the conceptual model.

Prefer:

> **Authority propagation:** Agent handoffs now carry governing anchors and requirements explicitly, allowing receiving agents to verify what constrains their work.

Avoid:

> Updated the coordinator, workflow policy, and independent-review surfaces that implement the new handoff contract.

File paths may be included when they help reviewers navigate, but file inventory is secondary to behavior.

### Step 5 — Give the reviewer a map

When useful, include **Review notes** identifying the consequential or uncertain areas of the diff. Explain what judgment is needed and point to the relevant evidence (specific files, symbols, contracts, tests or design decisions). Order attention by consequence and uncertainty, not by diff order. A small diff can still require substantial risk explanation. For High impact, make the principal review questions and evidence gaps explicit; link deeper material instead of reproducing it.

Examples:

- the new security boundary;
- the compatibility-sensitive protocol change;
- the state migration;
- the central abstraction other changes depend on.

Do not enumerate every modified file.

### Step 6 — State verification as evidence

Verification should say:

```text
what was run/checked
→ what result was observed
```

Prefer:

> `go test ./...` — passed.

Over:

> Tests were added.

If verification was not possible, state what remains unverified.

---

## 3. PR body structure

A PR body must communicate these seven pieces of information:

1. Why the change exists.
2. What the system does differently after merge.
3. Why the chosen direction is appropriate when that reasoning is non-obvious.
4. What major implementation concerns changed.
5. What deserves reviewer attention.
6. How the result was verified.
7. Overall impact, the consequential dimensions and the reason for the classification.

These are **information requirements, not mandatory headings**.

Use the smallest structure that teaches them clearly.

### Adapt the information budget to impact

| Overall impact | Body emphasis |
| --- | --- |
| Small | One concise impact statement, why/what changed and actual verification. Include a review pointer when it helps; avoid redundant sections. |
| Medium | State the level and relevant dimension ratings with reasons, explain the conceptual change and implementation concerns, and identify focused review targets, relevant trade-offs and verification. |
| High | State the level and explicitly account for all impact dimensions (unaffected or unknown where appropriate), prioritize the principal risks and review targets, explain consequential decisions, trade-offs and verification gaps; include migration, rollout, recovery or compatibility implications when applicable. |

Keep the impact summary near the beginning (for example, **Impact: High —
authorization boundary changed**). A compact sentence, bullets or table may
express it; no mandatory heading, fixed length, numerical scoring or exhaustive
unchanged-dimension inventory is needed for Small or Medium. High assessments
can group unaffected dimensions to keep the summary readable. Explain the
ratings with concrete consequences, not just labels. Make material risks and
unresolved evidence visible even if they make the body longer.

The level changes how much context is needed, not the requirement for truthful
verification or the authority to set review gates. The author communicates
the assessment; reviewers independently validate it against the actual change.

### Default Medium/High format

```markdown
**Impact: <Medium or High>** — <reason and consequential dimensions>

## Why

<Describe the prior problem and desired outcome.
Include the before → after conceptual delta.>

<Optional mental-model diagram when useful.>

## What changed

- **Concern A:** <behavioral change and why>
- **Concern B:** <behavioral change and why>
- **Concern C:** <behavioral change and why>

## Review notes

<Only include when there are specific high-value review targets.>

## Verification

- `<command/check>` — <observed result>
```

### Optional sections

Add these only when they carry useful information:

```markdown
## Why this approach
```

Use when meaningful alternatives or trade-offs existed.

```markdown
## Follow-ups
```

Use when intentionally deferred work matters to understanding the PR.

```markdown
## Breaking change
```

Use for externally visible compatibility breaks and explain migration impact.

Do not create empty or filler sections.

### Detail follows consequence

Keep routine detail and full logs in retrievable evidence. Keep compatibility
breaks, irreversible effects, unresolved decisions and verification limits in the
body beside the claims they qualify. Do not bury them in a link to meet a word or
bullet budget. Link architectural detail when it supports review without making
the reviewer reconstruct the central decision from several documents.

### Cold-reader test

Before publishing, ask:

> Could a competent engineer who has never seen this repository explain after one read:
>
> 1. why this PR exists;
> 2. what fundamentally changes;
> 3. which concepts/files matter most;
> 4. where review attention should go;
> 5. whether the change was actually verified;
> 6. why its impact level is justified and which risks deserve attention?

If not, improve the narrative.

If yes, stop writing.

More detail is not automatically better.

## 4. Small, straightforward changes

For a demonstrably Small-impact, single clear concern, use a short paragraph,
a concise impact statement and relevant verification when separate sections
would repeat the same fact. Judge by consequence and reader needs, not file
count. A one-line authorization change may need the High format; a mechanical
rename across many files may need only this compact format. No heading or
line count is required when the necessary information remains clear.

**Example:**

```markdown
Correct the README installation import path to match go.mod; the documented
`go install` command previously named the wrong package.
Impact: Small — documentation-only correction; no runtime or contract change.
Verification: Read the rendered Markdown and checked the path against go.mod.
```

## 5. Relationship to commit messages

Commits (governed by `git-commit-discipline`) explain individual changes at the micro level. The PR body explains the whole at the macro level. They should not duplicate each other:

- **Commits say:** "In this specific file, I changed X because Y"
- **PR body says:** "We had problem P, so we changed approach A to approach B, which touched these files for these reasons"

A reviewer reads the PR body first for the story, then dives into individual commits for the details. The PR body is the map; the commits are the terrain.

**Do not copy-paste commit messages into the PR body.** The body is a synthesis, not a concatenation.

## 6. Failure modes

- **`gh pr create` fails:** Report the error to the user with the command output. Do not silently skip PR creation, do not fall back to printing the body as text, and do not retry without understanding why it failed (auth issue? branch already has a PR? title conflict?).
- **Mixed-concern commits:** If the branch has commits mixing unrelated concerns, either clean up the branch first (interactive rebase or squash) or describe what was tried and abandoned in the Follow-ups section. Do not ignore mixed concerns — they make the body harder to write and the PR harder to review.
- **Shared-state drift:** Body synthesis and PR creation should happen in quick succession. If you synthesize the body, then make more changes before creating the PR, reassess impact and re-synthesize — the body no longer matches the diff.
- **No diff to synthesize from:** If `git diff main..HEAD` is empty but commits exist, the branch may need rebasing. Do not create a PR with an empty diff.
