# Frontend state transitions

Use this technique when related events have made a workflow's behavior hard to
follow or test. Separate the decision about what state comes next from rendering
and effect execution. This is one application of a functional core with an
imperative shell: pure decisions inside, interaction with external systems at
the boundary. It does not require an extra architecture layer.

## Choose the smallest useful model

| Situation | Sufficient starting point |
| --- | --- |
| Independent disclosure or checkbox | Local state and a direct handler |
| Filtered items, totals, action availability | Pure derivation from current authoritative inputs |
| Several events change related workflow state | Cohesive state plus an explicit transition owner; a pure reducer often helps |
| Existing store, form controller, or query cache owns the lifecycle | Extend that owner; do not add a parallel copy |

More elaborate statecharts or an effect-command abstraction must earn their cost
through actual coordination needs. A reducer can be local to one component and
need not be exported or moved to another file.

## A bounded example

Assume a save workflow whose accepted contract allows a new attempt only from
ready or failed. Only the active attempt may complete it. The adapter supplies a
fresh attempt identity for each accepted save; input validation and payload
ownership are outside this small example.

```typescript
type SaveState =
  | { status: 'ready' }
  | { status: 'saving'; attempt: number }
  | { status: 'saved' }
  | { status: 'failed'; message: string };

type SaveEvent =
  | { type: 'saveRequested'; attempt: number }
  | { type: 'saveSucceeded'; attempt: number }
  | { type: 'saveFailed'; attempt: number; message: string };

function transition(state: SaveState, event: SaveEvent): SaveState {
  switch (event.type) {
    case 'saveRequested':
      return state.status === 'ready' || state.status === 'failed'
        ? { status: 'saving', attempt: event.attempt }
        : state;
    case 'saveSucceeded':
      return state.status === 'saving' && state.attempt === event.attempt
        ? { status: 'saved' }
        : state;
    case 'saveFailed':
      return state.status === 'saving' && state.attempt === event.attempt
        ? { status: 'failed', message: event.message }
        : state;
    default: {
      const unexpected: never = event;
      return unexpected;
    }
  }
}
```

The contract deliberately ignores duplicate requests while saving and obsolete
completion events. Other workflows may need explicit rejection feedback. Derive
`isSaving` or `canSave` from this state instead of maintaining extra flags. The
closed event union helps check declared cases; validate untrusted external data
before constructing events. TypeScript does not provide runtime validation.

## Complete the effect boundary

The function computes state; it does not save anything. The actual owner must
couple admission of a save with starting its effect so a duplicate handler call
cannot launch an extra request after the transition rejected it. Use the existing
framework/store mechanism for this coordination. In React, do not assume a
dispatch synchronously changes the state captured by the current handler, and
do not execute I/O inside a reducer or state-updater callback.

Keep interaction-triggered effects at the appropriate event boundary and ongoing
external synchronization in the framework lifecycle mechanism. A reducer used
by React's `useReducer` returns the next state; the hook returns state and
dispatch, and does not execute effect commands.
Cancellation and obsolete-result suppression are different obligations: cancel
owned work where supported, and prevent obsolete results from updating current
state even when cancellation cannot stop the operation. Local cancellation does
not prove a remote write was rolled back.

Test the real transition with permitted and rejected sequences, including a
failed attempt, retry, and late completion from the older attempt. Then verify
the actual event-to-effect-to-render path at the appropriate integration level,
including duplicate initiation and visible recovery. Passing transition tests
does not establish correct UI wiring, cleanup, or remote side effects. Reuse
adequate existing tests; pure decisions do not need a browser merely because the
application has a frontend.

## Primary references

- [React: extracting state logic into a reducer](https://react.dev/learn/extracting-state-logic-into-a-reducer) — selection, purity, and test trade-offs.
- [React: choosing the state structure](https://react.dev/learn/choosing-the-state-structure) — related state and derived values.
- [React: you might not need an Effect](https://react.dev/learn/you-might-not-need-an-effect) — event effects versus synchronization.
- [React: useReducer](https://react.dev/reference/react/useReducer) — reducer return contract and dispatch semantics.
- [React: synchronizing with Effects](https://react.dev/learn/synchronizing-with-effects) — cleanup and obsolete fetch results.

The example is original and framework-neutral; the React links explain how the
same boundaries apply in that framework.
