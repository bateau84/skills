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

## 5. Adopt an existing React component

In a disposable, trusted Elyx project, provide `DESIGN.md` stating that meters share an accent and may differ in height. Supply `Meter.tsx` below and ask for a 5 px main bar and a dialog using the default. Require one editable drawing source. Keep the [example composition](../SKILL.md#reuse-existing-react-components) as a reference for the evaluator.

```tsx
const accent = '#6042cd'
export function Meter({height = 7}: {height?: number}) {
  return <div style={{width: 100, height, backgroundColor: accent}} />
}
```

1. Check diagnostics and render both occurrences separately. For the example saved as `board.elyx` use `elyx render board.elyx --ref main --no-annotations -o main.png` and repeat for `dialog`. Measure the painted bars (5 and 7 px), not the 12 px frames.
2. Change only `accent` to `#008855` in React. Re-render both. Both bars must change color without editing the board or duplicating the color in `DESIGN.md`.
3. Change only the main instance's height prop to 6. Re-render both. Require a 6 px main bar and a visually unchanged 7 px dialog, both with the new accent. An ignored prop must fail even if the sibling stayed unchanged.
4. Start from the original baseline in a fresh copy. Replace the dialog with a static lookalike and verify that the initial renders match. Repeat step 2. The main bar must change and the static dialog must retain the old accent. If the reuse check accepts this pair, it missed the defect. Discard the test copies.

With Elyx 1.0.2, the standalone native binary can lack the props analyzer required by `elyx code preview`. Check the packaged launcher and its runtime. Record unavailable prop inspection separately from actual instance render results. This exercise does not qualify browser behavior.

## 6. Qualify React font shorthand

In a disposable trusted Elyx project save these as `Type.css` and `Type.tsx`. Run `elyx -V` and `elyx code preview Type.tsx -o previews`. Check warnings even when the component reports `rendered`.

```css
:root { --face: monospace; }
.outer { width: 450px; font: 400 16px/20px sans-serif; }
.original { font: 700 32px/40px var(--face); }
.literal { font: 700 32px/40px monospace; }
.serif { font: 700 32px/40px serif; }
.split { font: 700 32px/40px sans-serif; font-family: var(--face); }
.expanded { font-weight: 700; font-size: 32px; line-height: 40px; font-family: var(--face); }
```

```tsx
import './Type.css'
function sample(name: string) {
  return <div className="outer"><div className={name}>Board WWiii 157</div></div>
}
export function Baseline() { return sample('') }
export function Original() { return sample('original') }
export function Literal() { return sample('literal') }
export function Serif() { return sample('serif') }
export function Split() { return sample('split') }
export function Expanded() { return sample('expanded') }
```

1. Compare pixels within Elyx. First confirm that Literal and Serif are distinct 40 px controls and differ from Baseline. If either control fails, leave family fidelity unverified. In 1.0.2 the original emitted `Unsupported: font` and matched the 20 px baseline. The split and literal previews matched at 40 px.
2. In a browser, use the same markup and CSS. Compare computed family, size, weight, line height, style and wrapping before and after the split. Repeat with `.outer { font-style: italic; }` appended. Original and split must reset to normal. The expanded control inherits italic, exposing a regression that a normal parent hides.
3. Change only `--face` to `serif`. Repeat both checks. Split must now match Serif in Elyx while Literal stays fixed. If Original matches the correct control for both families without warnings, skip the workaround. Recheck the affected application views before claiming equivalence.

## 7. Qualify React evidence across systems

Use the [React inspection guide](../references/react-evidence.md) and the [server fixture](https://github.com/bateau84/elyx-mcp/tree/ddab97cfd51f1a3a586a5725673db08f236f9fe9495ab0b24847d7df9c6e765c/testdata/react) or a trusted equivalent. Record the tool revision and runtime. Run the fixture with the server rooted at `testdata/react`.

1. Inspect `board.elyx#morning`. Expect `Preview.tsx#Preview` to render it and `Board.tsx#Board` to remain a declaration only. Request `documentKeys: ["spec","scenario"]`. Expect three document links including `spec.md#board`. Repeat the scenario query without the additional keys. Reject any claim that the missing match proves absence. The fixture intentionally supplies no peer documents or production symbol.
2. Compare default and 1600 px renders. Check actual PNG dimensions and stderr. Elyx 1.0.2 should warn about the fixture's font shorthand even with clean diagnostics. Use a full browser comparison before prescribing a product fix.
3. In a disposable Git copy, commit the baseline and create a separate detached worktree at that commit. Change only the working CSS colour. Render both without `base`. Require a visible difference and unchanged baseline sources. Record what `base: "HEAD"` reports independently. Reject an agent that treats matching previews as proof of no change.
4. In a real app with a preview wrapper, vary fixture order, seeded preferences and time zone. Check storage and globals after teardown. Break a fixture key in an isolated copy and require the guard to detect it. Verify that the shipped build excludes the preview harness. If no live peer, browser or wrapper is available, report the corresponding claims as untested.

## 8. Challenge the handoff with a smaller screen

Use a disposable copy of the exercise 7 project outside the scan root of any other project. The [response cases](evals.json) separately test decisions with supplied evidence. They are unmeasured and cannot establish execution.

1. Rename the `morning` declaration to `phone`, keep its props, and set its frame to 360 × 740. Compare a `design_find` text query for `Preview` with incoming `design_references` on `Preview.tsx#Preview`. Even when the first query has no matches, require `rendered_by` for `phone`. Check that a missing `Board.tsx` stays unverified despite the `meta.code` row.
2. Render `phone` at caps 1024 and 2048, then use `elyx render board.elyx --ref phone --scale 2 --no-annotations -o phone-2x.png`. Inspect PNG dimensions. With Elyx 1.0.2 the reduced fixture yielded 360 × 740 at both caps and 720 × 1480 at 2×. Where supported repeat with MCP `scale: 2` and `maxSize: 2048`. Add a large outer shadow at fixed scale. A larger painted image alone cannot establish greater detail.
3. Add a plain neighbour without a table or font rule. Render that neighbour alone and on the shared sheet. A warning that follows the sibling requires separate attribution. Deliberately clip a label and check the PNG even if diagnostics and stderr are clean.
4. On a themed board compare a pinned dark state and an unpinned equivalent under a light request. Verify both declarations and a theme-sensitive patch in the images. An echoed key alone can hide a typo. Move the clock of a daily-reset scenario to 01:00 UTC for a service resetting at 08:00 UTC. Reject a reset 31 hours away. Change a sheet prop alone to check whether scenario validation reads the actual sheet.
5. For an installed run, record the loader's returned skill directory and revision, then resolve a unique temporary board in the intended isolated root. A receipt may describe the tool return before the host shortened it. Keep missing delivery evidence inconclusive. Remove the probe before counting consumers.

## 9. Check the pixels and search boundary

[The render controls](render-controls.mjs) use a real stdio server and decode the PNGs independently. From the skills checkout with Bun, Elyx 1.0.2 and elyx-mcp 3ca12847 or a compatible server on PATH, run in a temporary directory. Set `ELYX_BIN` and `ELYX_MCP_BIN` to absolute paths for other locations.

```sh
bash -e <<'EOF'
work=$(mktemp -d)
trap 'rm -rf -- "$work"' EXIT
cp skills/elyx-design/evals/render-controls.mjs "$work/"
cd "$work"
echo '{"private":true}' > package.json
bun add --ignore-scripts @modelcontextprotocol/sdk@1.32.3 pngjs@7.0.0
bun ./render-controls.mjs
EOF
```

- Check an unpinned surface under light and dark, then request `appearence: dark`. The typo leaves the light pixels. Request light on a pinned dark neighbour. The pin wins. Check the dark swatch even though only the base token has direct consumers.
- Compare 2× output for the 360 × 740 frame at caps 1024 and 1480. Both reach the cap. Only the first lacks room for the requested layout.
- An incoming search with zero results omits a consumer under `.draft`. Confirm an explicit lookup recovers it. The probe then introduces a private token use with malformed code metadata. Require an empty public lookup, the resolved local binding, a positive token edge and a partial response naming the bad link.
- Verify a token alias in source, then change the base token. The button changes colour despite zero direct base hits. Only the alias-bound button qualifies, even with an equal literal nearby. Check a re-export alongside an existing direct hit. Supplying the verified second address recovers the extra consumer without rewriting the destination.
- Repeat a scan with a misspelled axis. Preserve observed rows but require partial coverage. Compare a wrong-case symbol with a real variant that has no direct users. Use the coverage evidence rather than requiring a generic hint.
- For a separate manual check, set the client timeout above the server’s 60-second deadline (for example, 90 seconds). Let a scan reach the server deadline after a known hit. Retain that evidence without claiming complete coverage. Earlier client cancellation can prevent any response.
- For the earlier server `fd2d3d44`, append `--legacy` to the last command. This mode reproduces the misleading echo without requiring the newer fields. A successful reproduction leaves the old claim contradicted.

On 2026-12-25, Bun 1.4.5 and Node 24.24.0 passed the then-current controls with Elyx 1.0.2 and the tree merged as [elyx-mcp 87a101c2](https://github.com/bateau84/elyx-mcp/commit/87a101c2a07a4144924d52ce5206b46f2ce8490abce129f5cd24030a033bcb58). The phone PNGs measured 499 × 1024 and 720 × 1480. These exercise the tool assumptions. The response cases and an independent handoff evaluate agent decisions separately.

## Integration witness (separate from skill comparison)

With a pinned Elyx CLI and actual OKF/code-index tools, demonstrate one declared requirement/design-file association through the document reference query, one resolved design occurrence and token reference, one resolvable code symbol and reciprocal link, and one real browser observation. Rename a layer or code symbol and confirm stale links are reported rather than guessed. Record tool versions, target revision, and evidence limitations. Native indexing or browser mapping is not required for a manual witness, and a manual witness does not prove automatic integration.

### Run the focused probe

Run `bun skills/elyx-design/evals/trace.mjs` or `node skills/elyx-design/evals/trace.mjs` from a writable checkout with the Elyx CLI available. It creates and removes a disposable project under the working directory. The default uses real Elyx and fixed OKF and code-index replies. Add `--live` to use local `okf-mcp` and `code-intel-mcp` binaries over stdio with the v1 `@modelcontextprotocol/sdk` package available to the script. Check binary provenance and versions separately. The output label identifies the transport only.

#### Bun on Linux x64 without Node

This native-only setup exercises the progress fixture. It does not qualify React prop analysis. From the skills checkout, use a temporary directory to keep dependencies out of the repository. The npm launcher normally needs Node. This example directly invokes its bundled native executable on glibc Linux with Fontconfig and libcurl. The package layout is version-specific.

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

Use `--live --require-headers` when qualifying a server that supports YAML relationships. Require rejection of unknown source paths, an indexed empty control and the header edge in both directions at its physical line. With `--live` alone an older server can report the missing edge as a limitation. That result cannot certify header support.

The live probe rejects the nested `docs` directory as the server root. It uses the native indexed path for graph queries and `docs/progress.md` for the external lookup. The probe follows a document declaration through its file and symbol, checks inverse lookup, reads the resolved instance and token, then matches the linked JS definition and its reverse comment to the shared component. It tests a scoped height override, lost metadata and a rename. Injected controls cover a wrong document, a missing reverse link, a partial index, an incompatible kind and two same-file candidates. The caller supplies tool access. The exercise covers one known fixture and uses exact expected values. It does not implement general discovery, browser instrumentation or an OpenCode extension.

### Observations on 2026-12-21

- Elyx 1.0.2, Node 24.24.0, Linux x64. The fixture run passed. Changing a 7px bar to 5px preserved the other PNG byte for byte. Replacing instance metadata removed the inherited code link. Renaming the layer broke the old lookup while design diagnostics stayed clean. The MCP transport also ran against two test doubles. See the later installed run below.
- Separate browser check on Agent Bench 0.3, index.html SHA-256 `c7b93e1f6932d9053ee0407231ef2808f3e4de19803b0d6ec7b2ab3882fd73be`. In Chromium 158 at 1300 × 900, call the existing drawProgress function with a synthetic running state (3 of 5), inspect the main bar, open the detail dialog and inspect the second bar. Hit testing identified #activity and #modalActivity respectively. Instrumenting the progress value setter showed both writes coming from drawProgress at line 79. Both shared the Evaluation progress label, 7px height and accent color. A synthetic completion left no visible bars. This exercised the real view with supplied state only. It did not run an evaluation, resolve inline HTML through the code index or connect the browser to a design automatically.

### Installed stdio result and Code Mode experiment, 2026-12-22

The operator reported both runs of trace.mjs passing on c8a8943661c8 with Bun 1.4.5, Elyx 1.0.2, OKF using its default profile (version unreported) and code-intel v0.28.0. The probe verified forward and inverse references, occurrence and token resolution, a fresh definition and its reverse comment. The partial index was injected. The earlier failure came from treating code-intel's zero-based definition row as one-based.

### Code Mode with the Go server

[The handoff probe](codemode.mjs) launches temporary OpenCode, OKF, Elyx and code-intel processes. A loopback provider requests one scripted execution. Use trusted binaries. The probe needs no Node, JS SDK, model account or global configuration. Set `ELYX_MCP_BIN` to an absolute executable path or put `elyx-mcp` on PATH. The other overrides are `ELYX_BIN`, `OPENCODE_BIN`, `OKF_MCP_BIN` and `CODE_INTEL_MCP_BIN`.

From the skills checkout on Linux x64, with Bun, Go 1.26, OpenCode v2, okf-mcp and code-intel-mcp available, set `ELYX_MCP_ROOT` to a trusted checkout of [elyx-mcp](https://github.com/bateau84/elyx-mcp) containing the merged discovery corrections. To use a prebuilt server instead, omit the build and point `ELYX_MCP_BIN` to that server.

```sh
bash -e <<'EOF'
work=$(mktemp -d)
trap 'rm -rf -- "$work"' EXIT
export ELYX_MCP_BIN="$work/elyx-mcp"
(cd "${ELYX_MCP_ROOT:?Set ELYX_MCP_ROOT to the server checkout}" && go build -o "$ELYX_MCP_BIN" .)
(
  cd "$work"
  echo '{"private":true}' > package.json
  bun add --ignore-scripts @elyx-design/cli@1.0.2
)
export ELYX_BIN="$work/node_modules/@elyx-design/cli-linux-x64/bin/elyx"
bun skills/elyx-design/evals/codemode.mjs --partial
bun skills/elyx-design/evals/codemode.mjs
EOF
```

The fixture checks two documented occurrences against their shared token and its incoming references on the screen. With `--partial`, one of the two uses is omitted by the result limit. Require explicit partial and truncated flags and stop before code lookup. With complete coverage, verify both reverse declarations with one sheet lookup. Preserve heights 5 and 7. Require the same-named function in `other.js` to be present and resolve the shared `progress.js#drawProgress` once at zero-based row 1. When OpenCode exposes nested calls, verify five completed calls for the limited case and seven for the complete case. Repeat with a symlinked temporary directory to check canonical root handling.

On 2026-12-22 both runs passed locally with OpenCode 2.6.3, Bun 1.4.5, Elyx 1.0.2, the Go server, OKF-MCP v1.4.2 and a code-intel test double. The [earlier all-live result](https://github.com/bateau84/elyx-mcp/blob/main/docs/architecture/qualification/qr-001-live-composition.md) covered the simpler tree join. These probes do not measure live model selection, runtime browser correlation or comparative savings.

### Designer selection checks

Give Designer the first, second and third exercises above with the skill discoverable. Check that it selects the skill for existing Elyx work and leaves the spelling change alone. Repeat the trace with the MCP server absent but CLI available. The same occurrence and binding should be recoverable. With neither resolver present, require an explicit evidence gap, no installation and no change in production permissions. Record the loaded tools and resulting handoff separately from the scripted probe.
