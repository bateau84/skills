# Inspect and hand off an Elyx occurrence

Use the tools already exposed by the host. Server aliases vary. Confirm the selected project root and source revision before joining data. For an authorized local setup, the [server README](https://github.com/bateau84/elyx-mcp#run) describes the separate CLI and stdio command. Use a trusted workspace because Elyx resolves imported files with the caller's permissions.

## From selection to evidence

1. Start with a design declaration, an OKF illustration, or a board selection. With `design_find`, use board coordinates rather than browser pixels. Confirm the containing view before accepting a hit. Ask for clarification when candidates remain ambiguous.
2. Call `design_tree` with the verified relative path, ref, override path and context. Project only the needed node fields, such as `instanceOf`, `code`, `meta`, `style` and `resolvedSize`. Retain the top-level `contexts`. The shared component can differ from the selected use.
3. For CSS follow the [React inspection guide](react-evidence.md). For native Elyx follow the binding on the property in question. Split a token address at its final `#`. Query `design_tokens` by declaring file and qualified name. It lists public exports and takes no context argument. An empty list can hide a private binding. Check the selected `design_tree` property under the intended context against the declaration and its variants. Equal colours alone cannot identify a binding.
4. Use `design_references` with the exact address. For a direct React export, verify that `code.file` belongs to this checkout, make it relative to the server root and append `#` and `code.export`. For root `/app` and file `/app/web/src/View.tsx`, query incoming `web/src/View.tsx#View` without a leading `./`. Keep `rendered_by` matches separate from declared product links.
5. Scope the scan. An optional `path` selects the **board scanned**, which can differ from the token file. For outgoing containment, pass the parent's override path and keep both `target` and `destinationTarget`. Omission groups overrides, `""` selects the root. An incoming override filter selects containment only.
6. Check [render evidence](react-evidence.md#judge-render-evidence) on the selected use and an unaffected neighbour. Compare the request, the declaration and `contextAssessment` where present. A pinned `@with-context` can override a request. Inspect each axis even when a second, unverified axis masks the override. Treat tree `contexts`, `working.reportedContext` and older `effectiveContext` as reports. Check custom axes against the project. To verify appearance, compare a known theme-sensitive patch on an unpinned light and dark control and on the selected occurrence, holding other inputs constant. Check `layoutStatus` and `working.layoutError`. If layout is unavailable or was never requested, keep the PNG and leave missing geometry and context unresolved.

### When a scan looks complete

- Compare `inventoryScope.scannedPaths` (attempts) with the intended boards. Check `failed`, `truncated`, `resolutionIssues` and `partial`. Hidden folders, `elyx_deps`, `node_modules` and symlinks fall outside normal discovery. `exclusions` samples skipped locations and `exclusionsTruncated` flags omitted samples. Git-ignored boards can enter the scan. Query a known in-scope regular board by explicit path if omitted. Respect symlink boundaries.
- Check `coverage.relations`, `documentKeys` and any `unobservedDocumentKeys` against actual metadata. Use `addressHint` to recheck the project-relative path, symbol, case and any document fragment. Treat suggestions as leads. Verify each claimed destination independently. An outgoing query with `sourceObserved: false` leaves the source unresolved. Direct token matches can miss a contextual variant supplying the value. Follow variant declarations under the active context.
- Read `metadataIssues` for malformed links. When `metadataIssuesTruncated` is true, inspect the affected sources before claiming complete coverage. A malformed `meta.code` leaves the implementation unresolved even when the same occurrence has a valid `uses_token` edge.
- Preserve partial matches. Report `interruption` or `failureDetails` and narrow the retry. A tool error supplies no rows for that call. Keep attempts distinct. With an older server, check inventory, bindings and keys in source or bound the answer to observed matches. Missing coverage fields cannot establish completeness.

## Compose only the evidence needed

The caller owns the join. In OpenCode Code Mode the following are example catalog names. Discover actual names and schemas before executing.

| Operation | Use its result |
| --- | --- |
| `okf.external_references` with `expected_root` and `document` | Discover the bundle and project relations, including `illustrated_by` or `represented_by` where present. Pass the verified path and optional symbol to `elyx.design_tree`. For file-only links, select a specific occurrence before claiming a match. Keep nested selection data separately when a declaration alone is ambiguous. |
| `elyx.design_tree` | Verify returned identity. Preserve each occurrence and context. Extract `code.file` and `code.export` separately from an unambiguous `meta.code`. Preserve `code.props` relevant to the state. |
| `intel.symbol_definition` with `project_root`, `file` and `symbol` | Match file, symbol and kind uniquely in a fresh, complete index. Resolve each path against its producer's root. A nested index can start at `/app/web`. Keep the indexed absolute path for code-intel selectors and the server-relative address for Elyx. Preserve the zero-based row. Reuse a lookup only for the same checkout, revision and address. |

For example, `screen.elyx#bar` at 5 px and `screen.elyx#secondary` at 7 px can share `progress.js#drawProgress`. Return both branches. When starting from code, query incoming design references by code address, then look up OKF declarations by design path and symbol. Report missing links explicitly. A definition match establishes source identity only. A capped trace miss leaves the route open. Inspect available reasons, then check unresolved imports and the route in source. Keep any source-confirmed path separate from an observed execution.

Without Code Mode, perform the same focused calls sequentially. Without the adapter, inspect CLI output and source directly. If a peer is unavailable, finish the independent checks and label unresolved links. Never enable a server, edit production code or widen permissions as a side effect of inspection.
