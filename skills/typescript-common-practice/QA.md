# typescript-common-practice Quality Assurance

Adversarial validation for any agent. Assume competent TypeScript production and review; attack false confidence from configuration and integration boundaries.

## QA criteria

Critic checks whether the green TypeScript signal covers what everyone assumes it covers:

- changed source or generated declarations are not silently excluded by tsconfig include/exclude, project references, build entrypoints, or test-only configs;
- CI and local scripts resolve the same pinned TypeScript/runtime/module assumptions;
- a declaration/public API remains usable from a real consumer rather than only inside the defining module;
- runtime schema/generated types and hand-authored types cannot drift into two competing sources of truth;
- barrel/re-export structure does not hide duplicate symbols, cycles, or a stale compatibility surface;
- no broad compiler option, ambient declaration, or global type augmentation makes an otherwise invalid core path appear safe.

Block when the claimed TypeScript verification does not actually cover the shipped source/API. Do not require maximal compiler strictness beyond the accepted repository contract.

For extracted frontend transitions, look for a second writer that bypasses the
owner or an effect that still starts after its event was rejected. Replay the
same input against retained state to expose hidden mutation or nondeterminism;
then challenge a late completion after newer work using the real adapter. A
correct standalone reducer cannot establish that every caller respects it. Also
check whether extraction duplicated a framework cache's authority or burdened a
simple control with an unnecessary application-wide protocol.

## QA depth

Increase depth for library/public API changes, tsconfig/project-reference edits, generated declaration pipelines, ESM/CJS or bundler transitions, and changes that add ambient/global types.
