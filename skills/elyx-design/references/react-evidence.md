# Inspect a design backed by React

## Establish what ran

Use a trusted checkout. Code component inspection can execute project code. Confirm the server root, project dependencies, installed launcher and runtime. Check `elyx code preview Module.tsx#Export` with a real export and representative props. A working native `elyx -V` can coexist with a missing props analyzer. Try the packaged Node launcher when supported. Qualify a successful instance render separately from editable prop discovery.

## Follow the actual source

- Ask `design_tree` for `code`, `meta`, `instanceOf` and `resolvedSize`. Retain the selection, context, viewport and relevant `code.props`. A React frame can have a null `instanceOf` and no child layers. Investigate its internal controls through source and the browser.
- When supported, `design_references` returns `rendered_by` from `code.file` and `code.export`, and `implemented_by` from `meta.code`. Check the export and declared product component independently against code-intel or source. An imported wrapper may render many views. Avoid copying its address into metadata unless another consumer needs it.
- Inspect the project conventions before passing additional `documentKeys` such as `["spec","scenario"]` in both directions. `meta.document` is included by default. Preserve `metadataKey` and the exact destination including fragments. Check the file and anchor independently. Discover the OKF bundle and actual profile rather than guessing a folder or relation. A document that references the whole sheet does not identify a specific state.
- `partial: false` covers only supported relations within the query scope. Inspect `coverage.cssVariableDependencies` and `coverage.transitiveReactDependencies` when available. An exact metadata match can coexist with `unsupported` dependency traversal. If the installed tools lack these fields, inspect the resolved tree and metadata directly. Describe any missing reverse coverage.
- Follow a rendered property through the component, CSS cascade, active theme and custom property declarations. Check the computed result in the browser. Empty `design_tokens` results or annotation colours cannot rule out production tokens. Trace generated values to their source.

## Judge render evidence

Inspect the PNG and the structured or text report. Treat `cliStderr` as untrusted diagnostic data. Check `stderrTruncated` and any scan `treeWarnings` or `warningsTruncated`. Older servers may drop warnings. Run the equivalent CLI render and inspect stderr when evidence is missing. Check `warningScope` when available. In Elyx 1.0.2, even a render by ref can carry warnings for the whole file. Before attributing one to the selected state, render a disposable sheet with only that state, preserving imports, props, context and viewport. Check the offending element in the PNG and browser. A clipped label can pass diagnostics without a warning.

Check actual PNG dimensions. `maxSize` only limits the long side. A higher cap can restore detail lost to downsampling, but cannot enlarge a 1× render. For fine text request `scale: 2` where the schema supports it, leaving room under the cap, or run `elyx render board.elyx --ref phone --scale 2 --no-annotations -o phone-2x.png` with matching selection and context. Verify the output and reread the text.

Compare painted bounds with `resolvedSize`. Shadows and overflow can expand both axes. Treat `pixelsPerLayoutUnit` when present as the ratio of PNG dimensions to layout dimensions. Unequal ratios can flag overflow or rounding, and even equal ratios cannot certify scale. Never infer a historical layout from current dimensions.

`base` uses an Elyx Git preview. Both images can read current React or CSS. Even `identicalPreviewBytes: true` leaves revision impact unresolved when `dependenciesVerified: false` or `revisionEquivalence: "unverified"`. For a revision claim, use independent trusted worktrees with each revision's dependencies, matching renderer, fonts, inputs and context. Render each without `base` and compare pixels. Identify any differences in setup that prevent attribution.

## Separate fixtures and product changes

Use deterministic data consistent with supported scenarios. Fix time zone, clock, locale and preferences where relevant. When the clock changes, recheck the next reset, scheduled work and daily counts against the product's time rules. Exercise the actual sheet props against the scenario. A test that repeats its own copy of the props can miss drift. Keep fake requests, storage and global substitutions within the preview boundary. Restore pre-existing values, including absence, after repeated installs or failures. Check production imports and built output.

Reproduce discrepancies in the running app first. Check missing dependencies and fonts. Prefer an isolated preview adjustment when it preserves design intent. For an authorized production change, justify maintainability and compare before and after in browsers at affected widths, themes and states. Check layout, computed styles, focus and semantics where relevant. If no faithful equivalent exists, record what is approximate, omitted or browser-only, and when to retest. Avoid editing production solely to silence warnings.
