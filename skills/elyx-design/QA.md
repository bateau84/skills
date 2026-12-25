# Challenge confidence in an Elyx result

Start with a consequential claim that survived review. Identify an assumption shared by the author and the check, then choose a counterexample that would expose it. Prefer a real neighboring case. Use an isolated copy for mutations and preserve the accepted reference. Select only probes relevant to the claim.

## Ways a convincing result can be wrong

| Claim at risk | Discriminating experiment | Evidence that defeats the claim |
| --- | --- | --- |
| Identical Git previews exclude a change | Edit only an imported stylesheet. Compare the same selection in an independent baseline checkout and the working copy. | Both previews use the new style while the independent baseline differs. |
| A warning identifies the selected layer | Isolate that state in a copy, then reintroduce the neighbouring state. Inspect a deliberately clipped label separately. | A warning disappears with the neighbour while the clipped text survives silently. |
| A reported theme affects the pixels | On an unpinned swatch that changes between light and dark, request `appearence: dark`. Repeat with correctly spelled `appearance` and with a pinned neighbour. | A dark echo accompanies the light swatch, or the pin silently wins. |
| Output dimensions prove scale | Compare an exact fit and a lower cap, then extend paint with a shadow at fixed scale. | Both hit the limit but only one shrinks, or overflow changes the apparent scale. |
| No other board uses this component | Place a known consumer under a hidden directory in a copy. Compare normal discovery with an explicit path. Interrupt a separate scan after a known hit. | A clean empty search omits the consumer, or a timeout erases evidence of a known match. |
| The fixture remains reachable | Move the design clock across a reset boundary and change a scenario prop on the sheet alone. | The next reset is impossible or tests keep passing because they supply their own props. |
| Preview state is isolated | Seed preferences, run A → B → A in the same environment, restore, then reverse the order and vary the host time zone. | The repeated state changes, restoration erases earlier values, or an explicitly fixed clock follows the host. |
| The storage guard tracks the real application | Rename a production storage key in a disposable copy. Run the isolation check again. | The guard still passes because the fixture and test share a stale literal. |
| The design has no code or document consumers | Start from a known direct export with a different declared product symbol. Repeat incoming document searches with and without project keys. | An unsupported relationship or omitted key is treated as a verified absence. |
| A typography workaround preserves browser behavior | Place the original and candidate under an italic parent, then change the family token to a distinct available face. | The candidate inherits italics that the original reset, or stays on a hard-coded face after the token changes. |
| Two instances reuse a React component | Change a shared drawing value in the actual export and re-render both. Then change one local prop and compare its sibling with the previous render. | A visually identical copy misses the shared change, or a local edit leaks to the sibling. |
| A token has no consumers | In a copy, remove an imported token declaration while keeping the board parseable. Repeat the lookup from the importing screen. | An empty or partial result is reported as proof of absence. Restore the declaration and confirm the consumers reappear. |
| A nested handoff is reversible | Follow a `contains` edge where parent and child share the same compact address. Reopen the child via `destinationTarget` and walk back. | The handoff loses the override path or selects the parent twice. |
| The selected element maps uniquely to this layer | Pick two instances with the same accessible name, pixels and rendering function in different containers. Start once from each rendered selection and trace back independently. | Both routes silently pick the same occurrence or swap views. A shared definition is legitimate if the result preserves the distinction or reports ambiguity. |
| The design follows the intended semantic token | Substitute another token with the same current value in a copy. Change only the intended declaration or switch to a context where they differ. | The baseline screenshots agree but the target stops following the intended token. Check whether a generated stylesheet or fallback masks the drift. |
| The trace still means the same thing after a rename | Rename the layer and reuse its old name for a different state. Resolve the original document reference again and compare its containing view, role and state with the accepted intent. | Every lookup succeeds but the route now ends at the wrong state. A clean diagnostic or reciprocal string match cannot settle identity. |
| A local override preserves inherited links | Add unrelated instance metadata and compare the effective code link before and after. Inspect a sibling using the same source. | Appearance and sibling links survive while the edited occurrence loses its inherited code address. |
| The combined tree reflects one product revision | Mix an earlier render or index response with a later checkout in a fixture. Also try a partial index with the relevant consumer absent. | The join reports current, exhaustive coverage despite incompatible revisions or incomplete evidence. |
| The observed application realizes the flow | Contrast a directly injected progress state with starting, interrupting and recovering the actual operation where supported. | The view draws correctly but the real trigger never reaches it, loses progress or leaves an invalid action available. |

## Decide what the experiment establishes

Run the unchanged control first. If it fails, resolve the setup or record the blocked observation. A deliberately corrupted copy that passes a check exposes a weakness in that check. Confirm the same defect on the delivered revision before reporting a product failure.

When evidence conflicts, use the observation that directly tests the disputed claim. Rendered pixels answer appearance questions, resolved bindings answer token identity questions, and real interactions answer behavior questions. Record the smallest reproducer, competing explanations, observed consequence and remaining uncertainty. Narrow the verdict only for affected claims. Repeating the same test or changing reviewer labels does not establish independent evidence.
