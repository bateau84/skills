# Inspect and hand off an Elyx occurrence

Use the tools already exposed by the host. Server aliases vary. Confirm the selected project root and source revision before joining data. For an authorized local setup, the [server README](https://github.com/bateau84/elyx-mcp#run) describes the separate CLI and stdio command. Use a trusted workspace because Elyx resolves imported files with the caller's permissions.

## From selection to evidence

1. Start with a design declaration, an OKF illustration, or a board selection. With `design_find`, use board coordinates rather than browser pixels. Confirm the containing view before accepting a hit. Ask for clarification when candidates remain ambiguous.
2. Call `design_tree` with the verified relative path, ref, override path and context. Project only the needed fields, such as `instanceOf`, `code`, `meta`, `style` and `resolvedSize`. The shared component can differ from the selected use.
3. For CSS follow the [React inspection guide](react-evidence.md). For native Elyx follow the binding on the property in question. Split a token address at its final `#`. Check `design_tokens` on the declaring file, matching the qualified name and applicable context. Equal colours alone cannot identify a binding.
4. Use `design_references` with the qualified address. Incoming matches identify candidate consumers. An optional `path` scopes the **board scanned**, which can differ from the token file. For outgoing containment, pass the parent's override path and keep both `target` and `destinationTarget`. Omission groups overrides, `""` selects the root. An incoming override filter selects containment only.
5. Check the effective `coverage.relations` and `coverage.documentKeys` when available. An incoming override filter can narrow coverage to containment alone. Verify older servers' supported scope from their contracts. On partial results, retain matches and report failed paths, truncation or resolution issues. Narrow the scope or run `design_diagnostics` as appropriate. A clean limited board cannot establish project-wide absence.
6. Use `design_render` on the selected use and an unaffected neighbour. Compare the same context. With `base`, inspect the Git preview then working image. Compare separate trusted checkouts before deciding revision impact. Check warnings and image resolution even on success. Check runtime behaviour separately.

## Compose only the evidence needed

The caller owns the join. In OpenCode Code Mode the following are example catalog names. Discover actual names and schemas before executing.

| Operation | Use its result |
| --- | --- |
| `okf.external_references` with `expected_root` and `document` | Discover the bundle and project relations, including `illustrated_by` or `represented_by` where present. Pass the verified path and optional symbol to `elyx.design_tree`. For file-only links, select a specific occurrence before claiming a match. Keep nested selection data separately when a declaration alone is ambiguous. |
| `elyx.design_tree` | Verify returned identity. Preserve each occurrence and context. Extract `code.file` and `code.export` separately from an unambiguous `meta.code`. Preserve `code.props` relevant to the state. |
| `intel.symbol_definition` with `project_root`, `file` and `symbol` | Accept exactly one matching file and symbol from a fresh, complete index. Preserve the zero-based row. Reuse a lookup only for the same checkout, revision and address. |

For example, `screen.elyx#bar` at 5 px and `screen.elyx#secondary` at 7 px can share `progress.js#drawProgress`. Return both branches. When starting from code, query incoming design references by code address, then look up OKF declarations by design path and symbol. Report missing links explicitly. A definition match establishes source identity only.

Without Code Mode, perform the same focused calls sequentially. Without the adapter, inspect CLI output and source directly. If a peer is unavailable, finish the independent checks and label unresolved links. Never enable a server, edit production code or widen permissions as a side effect of inspection.
