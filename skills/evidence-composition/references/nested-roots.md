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
