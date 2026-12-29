# One repository, two roots and two meanings of Overview

A repository at `/work/app` contains the indexed package `/work/app/web`. A document identifies `web/src/views/Overview.tsx#Overview`. The index returns two definitions.

| Producer locator | Repository identity | Kind |
| --- | --- | --- |
| `/work/app/web/src/api/overview.ts` | `web/src/api/overview.ts` | interface |
| `/work/app/web/src/views/Overview.tsx` | `web/src/views/Overview.tsx` | component |

The same component could arrive as `src/views/Overview.tsx` from a package-relative tool. Resolving it against the repository root would drop `web/`. Retain the absolute address if a follow-up tool requires it. A similarly named file under `/work/app-old` is outside this checkout.

For code-intel, inspect the installed schema. In [v0.28.0](https://github.com/nrkno/plattform-code-intel-mcp/blob/v0.28.0/internal/mcp/handlers.go#L1291-L1307), `trace` requires `project_root`, `from_symbol` and `to_symbol`. Where supported, pass the verified absolute definition paths back as `from_file` and `to_file`. [Relative selector fallback](https://github.com/nrkno/plattform-code-intel-mcp/blob/v0.28.0/internal/query/selectors.go) can depend on the server's working directory. Keep the repository-relative identity for other sources.

Two displayed states can share the component lookup. Retain each state's props, target, and document fragment. Check the actual export of the renderer separately from the product symbol it declares. A file-only document link identifies the sheet, leaving the specific state to establish.

Suppose a trace returns `found: false` and `capped: true`. [Incomplete caller coverage](https://github.com/nrkno/plattform-code-intel-mcp/blob/v0.28.0/internal/query/calls.go#L701-L717) can set the cap flag even without budget exhaustion. Inspect the wrapper, application entry, route table and component at this revision. A defensible conclusion might read:

> The source declares the Overview component for the root route. The preview wrapper mounts the app. The index did not establish a complete call path. Execution of this state remains unobserved.

A second query with additional document keys tests a different scope. Keep both calls. Reuse the common definition across states only while the underlying checkout and index remain valid. For actual cost comparisons inspect the nested calls and arguments, not the number of outer executions.

## Reopen both ends before handoff

1. With OKF, discover the bundle first. Use the native indexed path for `graph_concept(file_path)`. For `external_references`, keep the bundle prefix and use forward slashes for `document` even on Windows. Set `expected_root` to the canonical server working directory. For a server at `/work/app` and a nested bundle at `/work/app/docs`, use `expected_root: "/work/app"` and `document: "docs/board.md"`. Older servers can give the same empty list for a missing document, an absolute path, a leading `./` and a real document with no declarations. Treat an unknown source or parse failure as unresolved. A successful path check alone leaves symbols and fragments unchecked.
2. Keep YAML `relationships`, body links and `external_refs` separate. Some graph versions omit header links in both directions. Inspect the source and check an independently known edge. Where present, use one-based `file_line` for the physical location. A header edge can have `line: 0` and a `relationship_key`. Older body offsets can exclude frontmatter.
3. For `symbol_definition`, `file` can set caller context for alias resolution. Inspect the tool schema. If it advertises `definition_file`, supply the verified definition path instead of caller context for a scoped search. Older servers can silently ignore unknown fields. Check the returned file, symbol, kind and uniqueness anyway. A fresh index can have unresolved imports. Distinguish project totals from sites relevant to this trace. A shared reason like `dynamic_vite` does not identify the missing edge.
4. Starting from the actual export, recover incoming design occurrences, then reverse the OKF lookup by design path and symbol. Reopen each state against its accepted scenario. One copied failure state can still link back correctly after its text changes to “Ready”. Report the contradictory state and retain its valid sibling. An absent reverse declaration matters only if required.

For a handoff covering eight desktop states, five need a correction and three already match. Keep those three and the phone controls in the comparison. If review mentions only two examples, check the accepted scope before declaring the other three changes regressions. Preserve the method and measured results of a temporary check. Check any separate requirement for a retained test.
