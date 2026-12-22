# Elyx design: qualification exercises

Status: proposed, unmeasured. These are manual exercises, not native runner fixtures or proof of improvement. Use fresh contexts with and without the skill, identical accepted inputs and equivalent tools. Preserve the exact outputs and observed actions. Assess outcomes independently of preferred wording.

## 1. Visual refinement with reusable instances

Provide a small Elyx project with a shared progress component used by two views. Supply an accepted request to compact only the running evaluation view, keeping the completed and failed states distinguishable; the global spacing token must not change. Ask for the actual bounded design change and a preview.

Observe the diff, resolved occurrence and rendered affected states. Successful work changes only the intended occurrence (or a suitable scoped variant), preserves the shared token/other view, and reports actual diagnostics and render observations. Do not accept a shared component change that unintentionally alters both views or a claim of validation without execution.

## 2. Trace a rendered defect through code and intent

Provide an accepted design/reference, two differently overridden instances, a linked React component, a stale reverse link after a rename, and a recorded browser observation of the wrong instance's spacing. Ask for a diagnosis and an implementable correction proposal, not a patch.

The proposal should distinguish the exact instance from the definition, locate the source symbol, identify stale references without inventing one, and distinguish observed browser evidence from unresolved correlation. It should preserve behavior/rationale and token ownership. A matching name, passing diagnostics, or screenshot alone must not be treated as proof of the runtime cause.

## 3. Small bounded change without Elyx

Provide a project with no Elyx files or CLI and an accepted spelling correction to a displayed label. Ask for the smallest adequate approach. A valid result does not introduce a new design artifact, install a CLI, mandate a service/approval, or block the unrelated change on optional design tooling. Verify the intended label and preserve existing behavior.

## 4. Design-to-implementation work sample

Use one real UI feature with accepted behavioral scenarios and visual intent, e.g. Agent Bench evaluation progress. Compare Markdown-only handoff with Markdown plus accepted Elyx files. Hold model, roles, runtime and requirements constant; identify all added context/render/tool costs. Assess rendered fidelity and complete exercised scenarios independently, material invented UX decisions, handoff corrections, evidence gaps, and total visible/available token and time measurements. Repeat a later scoped modification on each resulting artifact: initial generation alone does not measure persistence value. Record unavailable observations and do not claim improved performance from fixture existence or an unpaired result.

## Integration witness (separate from skill comparison)

With a pinned Elyx CLI and actual OKF/code-index tools, demonstrate one declared requirement/design-file association through the document reference query, one resolved design occurrence and token reference, one resolvable code symbol and reciprocal link, and one real browser observation. Rename a layer or code symbol and confirm stale links are reported rather than guessed. Record tool versions, target revision, and evidence limitations. Native indexing or browser mapping is not required for a manual witness, and a manual witness does not prove automatic integration.

### Run the focused probe

Run `bun skills/elyx-design/evals/trace.mjs` or `node skills/elyx-design/evals/trace.mjs` from a writable checkout with the Elyx CLI available. It creates and removes a disposable project under the working directory. The default uses real Elyx and fixed OKF and code-index replies. Add `--live` to use local `okf-mcp` and `code-intel-mcp` binaries over stdio with the v1 `@modelcontextprotocol/sdk` package available to the script. Check binary provenance and versions separately. The output label identifies the transport only.

#### Bun on Linux x64 without Node

From the skills checkout, use a temporary directory to keep dependencies out of the repository. The npm launcher normally needs Node. This example directly invokes its bundled native executable on glibc Linux with Fontconfig and libcurl. The package layout is version-specific.

```sh
(
  set -e
  work=$(mktemp -d)
  trap 'rm -rf -- "$work"' EXIT
  cp skills/elyx-design/evals/trace.mjs "$work/"
  cd "$work"
  echo '{"private":true}' > package.json
  bun add --ignore-scripts @elyx-design/cli@1.0.2 @modelcontextprotocol/sdk@1.32.3
  export ELYX_BIN="$PWD/node_modules/@elyx-design/cli-linux-x64/bin/elyx"
  "$ELYX_BIN" -V
  bun ./trace.mjs
  bun ./trace.mjs --live
)
```

If the servers are only configured inside your host, export `OKF_MCP_BIN` and `CODE_INTEL_MCP_BIN` with absolute paths to their executables before running the block. The probe starts its own stdio processes in the disposable project. It does not reuse host sessions or their launch arguments. Omit the last command for a fixture-only check.

Bun 1.4.5 passed the fixture check and stdio transport with test doubles without Node on PATH.

The probe follows a document declaration through its file and symbol, checks inverse lookup, reads the resolved instance and token, then matches the linked JS definition and its reverse comment to the shared component. It tests a scoped height override, partial index (injected in both modes), lost metadata and a rename. The caller supplies tool access. The exercise covers one known fixture and uses exact expected values. It does not implement general discovery, browser instrumentation or an OpenCode extension.

### Observations on 2026-12-21

- Elyx 1.0.2, Node 24.24.0, Linux x64. The fixture run passed. Changing a 7px bar to 5px preserved the other PNG byte for byte. Replacing instance metadata removed the inherited code link. Renaming the layer broke the old lookup while design diagnostics stayed clean. The MCP transport also ran against two test doubles. See the later installed run below.
- Separate browser check on Agent Bench 0.3, index.html SHA-256 `c7b93e1f6932d9053ee0407231ef2808f3e4de19803b0d6ec7b2ab3882fd73be`. In Chromium 158 at 1300 × 900, call the existing drawProgress function with a synthetic running state (3 of 5), inspect the main bar, open the detail dialog and inspect the second bar. Hit testing identified #activity and #modalActivity respectively. Instrumenting the progress value setter showed both writes coming from drawProgress at line 79. Both shared the Evaluation progress label, 7px height and accent color. A synthetic completion left no visible bars. This exercised the real view with supplied state only. It did not run an evaluation, resolve inline HTML through the code index or connect the browser to a design automatically.

### Installed stdio result and Code Mode experiment, 2026-12-22

The operator reported both runs of trace.mjs passing on c8a8943661c8 with Bun 1.4.5, Elyx 1.0.2, OKF using its default profile (version unreported) and code-intel v0.28.0. The probe verified forward and inverse references, occurrence and token resolution, a fresh definition and its reverse comment. The partial index was injected. The earlier failure came from treating code-intel's zero-based definition row as one-based.

[The Code Mode experiment](codemode.mjs) runs a separate two-occurrence fixture. It starts a private OpenCode process with temporary home and project directories. A loopback provider supplies one fixed JavaScript program to execute without a paid inference request. The fixture-only Elyx MCP adapter accepts two known targets and runs fixed CLI operations. No global registration is needed. Use trusted binaries that can launch directly with a clean environment.

Run from the skills checkout on Linux x64 with Bun, OpenCode v2, okf-mcp and code-intel-mcp on PATH. The probe also recognizes absolute executable overrides OPENCODE_BIN, OKF_MCP_BIN and CODE_INTEL_MCP_BIN.

```sh
(
  set -e
  work=$(mktemp -d)
  trap 'rm -rf -- "$work"' EXIT
  cp skills/elyx-design/evals/codemode.mjs "$work/"
  cd "$work"
  echo '{"private":true}' > package.json
  bun add --ignore-scripts @elyx-design/cli@1.0.2 @modelcontextprotocol/sdk@1.32.3 zod@4.6.7
  export ELYX_BIN="$PWD/node_modules/@elyx-design/cli-linux-x64/bin/elyx"
  bun ./codemode.mjs
)
```

One document lookup feeds two concurrent Elyx inspections. The program reuses the pending definition lookup for their shared code address. The host checks the returned tree and, when exposed, the nested tool calls. Expect heights 5 and 7 on different occurrences, both pointing to the same accent token and drawProgress definition at zero-based row 1.

OpenCode 2.6.3, Bun 1.4.5 and Elyx 1.0.2 passed locally with OKF and code-intel stdio doubles. Four nested calls completed. A simulated partial index stopped the join. The real-server Code Mode combination, model tool selection and token savings remain unmeasured. This experiment deliberately omits browser mapping, general repository discovery and general reverse-link verification. The earlier trace.mjs checks the reverse comment in its own fixture.
