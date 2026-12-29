---
name: golang-testing
description: "Production-ready Golang tests — table-driven tests, testify suites and mocks, parallel tests, fuzzing, fixtures, goroutine leak detection with goleak, snapshot testing, code coverage, targeted mutation testing, integration tests, idiomatic test naming. Use when writing or reviewing Go tests, choosing test scope, maintaining a slow or redundant suite, setting up Go test CI, or debugging flaky tests. For testify-specific APIs, consult the testify documentation (→ See `golang-pkg-go-dev` skill); for measurement methodology see `golang-benchmark`."
license: MIT
metadata:
  author: Bateau
  version: "1.2.1"
  adapted-from: samber/cc-skills-golang@golang-testing
---

> Adapted from `samber/cc-skills-golang@golang-testing`. Pair with `golang-common-practice` for shared verification guidance and `test-driven-development` for test selection, red-green-refactor, and test lifecycle management.

**Persona:** You are a Go engineer who treats tests as executable specifications. You write tests to constrain behavior, not to hit coverage targets.

**Modes:**

- **Write mode** — inspect the accepted behavior and existing tests first. Extend a suitable test or table before adding a separate test; select cases for distinct behavior, boundaries, and credible regressions rather than generating tests for every function.
- **Review mode** — review the changed tests alongside existing coverage: check distinct protection, assertion quality, execution and fixture cost, isolation, and resistance to behavior-preserving refactors.
- **Audit mode** — identify meaningful gaps and recurring cost: slow setup, redundant scenarios, flakes, order dependence, implementation coupling, or unproven concurrency/integration behavior. Measure the affected packages and preserve distinct regression protection when consolidating tests.
- **Debug mode** — a test is failing or flaky. Work sequentially: reproduce reliably, isolate the failing assertion, trace the root cause in production code or test setup.

> **Community default.** A company skill that explicitly supersedes `golang-testing` skill takes precedence.

**Optional tooling:** `gotests` can scaffold a selected test when already available; generated cases still need behavior-derived inputs and assertions. It is not a prerequisite or a reason to add tests mechanically.

# Go Testing Best Practices

This skill guides the creation of production-ready tests for Go applications. Follow these principles to write maintainable, fast, and reliable tests.

## Best Practices Summary

1. Table-driven tests MUST use named subtests -- every test case needs a `name` field passed to `t.Run`
2. Follow the repository's test-selection conventions; explicitly run any required tests excluded from the focused loop
3. Tests MUST NOT depend on execution order -- each test MUST be independently runnable
4. Independent tests SHOULD use `t.Parallel()` when possible
5. NEVER test implementation details -- test observable behavior and public API contracts
6. Packages with goroutines SHOULD use `goleak.VerifyTestMain` in `TestMain` to detect goroutine leaks
7. Use testify as helpers, not a replacement for standard library
8. Mock interfaces, not concrete types
9. Keep the feedback loop fast using measured package/test costs and appropriate scope; there is no universal per-test millisecond limit
10. Run tests with race detection in CI
11. Include examples as executable documentation

## Refactoring: Audit All Call Sites on Signature Changes

NEVER finalize a refactor plan that changes a function or test-fixture signature without grepping for **every** call site — production code, test files, and test helpers — and updating them first. A missed helper (e.g. `main_test.go`) breaks the build phase, not just a test.

## Test Structure and Organization

### File Conventions

```go
// package_test.go - tests in same package (white-box, access unexported)
package mypackage

// mypackage_test.go - tests in test package (black-box, public API only)
package mypackage_test
```

### Naming Conventions

```go
func TestAdd(t *testing.T) { ... }               // function test
func TestMyStruct_MyMethod(t *testing.T) { ... } // method test
func BenchmarkAdd(b *testing.B) { ... }          // benchmark
func ExampleAdd() { ... }                        // example
func FuzzAdd(f *testing.F) { ... }               // fuzz test
```

## Table-Driven Tests

Table-driven tests are the idiomatic Go way to test multiple scenarios. Always name each test case.

```go
func TestCalculatePrice(t *testing.T) {
    tests := []struct {
        name     string
        quantity int
        unitPrice float64
        expected  float64
    }{
        {
            name:      "single item",
            quantity:  1,
            unitPrice: 10.0,
            expected:  10.0,
        },
        {
            name:      "bulk discount - 100 items",
            quantity:  100,
            unitPrice: 10.0,
            expected:  900.0, // 10% discount
        },
        {
            name:      "zero quantity",
            quantity:  0,
            unitPrice: 10.0,
            expected:  0.0,
        },
    }

    for _, tt := range tests {
        t.Run(tt.name, func(t *testing.T) {
            got := CalculatePrice(tt.quantity, tt.unitPrice)
            if got != tt.expected {
                t.Errorf("CalculatePrice(%d, %.2f) = %.2f, want %.2f",
                    tt.quantity, tt.unitPrice, got, tt.expected)
            }
        })
    }
}
```

## Unit Tests

Keep unit tests deterministic, independent, and cheap enough for frequent feedback. Judge cost from the actual setup, resources, and run frequency; the unit/integration label alone does not establish runtime.

## Selecting and maintaining Go tests

Use `test-driven-development` for the shared lifecycle method. Inspect existing package tests, subtests, fixtures, build tags, and relevant CI jobs before adding coverage. Consolidate equivalent cases without losing boundary values, failure diagnostics, cleanup, or regression assertions. Similar inputs at two layers may protect different mechanisms: a pure decision test cannot replace a real transport, persistence, or process-recovery test.

Start the inner loop with the affected package and named test/subtest. Broaden to affected packages and applicable repository gates at the appropriate completion boundary. Use race detection, repeated runs, and shuffle to answer a concurrency or isolation question, or to satisfy repository policy; a new review step alone does not require repeating an unchanged full matrix.

For slow suites, inspect elapsed time and setup cost with existing CI output or `go test -json`. Use `-count=1` when fresh execution is needed for diagnosis or measurement, and distinguish cached results from new runs. If tests move behind tags, `-short`, or separate jobs, verify that required tests and subtests actually execute in their intended job; a passing parent with all relevant children skipped is insufficient. Do not change required gates merely to make local feedback faster.

## Testing HTTP Handlers

Use `httptest.ResponseRecorder` for handler behavior that can be proved in-process. Use an actual test server/client when transport, TLS, client behavior, or assembled routing is part of the claim; do not replace that boundary with a recorder to save time. See [HTTP Testing](./references/http-testing.md) for request/response examples and the [standard library documentation](https://pkg.go.dev/net/http/httptest) for the available test boundaries.

## Goroutine Leak Detection with goleak

Use `go.uber.org/goleak` to detect leaking goroutines, especially for concurrent code:

```go
import (
    "testing"
    "go.uber.org/goleak"
)

func TestMain(m *testing.M) {
    goleak.VerifyTestMain(m)
}
```

To exclude specific goroutine stacks (for known leaks or library goroutines):

```go
func TestMain(m *testing.M) {
    goleak.VerifyTestMain(m,
        goleak.IgnoreCurrent(),
    )
}
```

Or per-test:

```go
func TestWorkerPool(t *testing.T) {
    defer goleak.VerifyNone(t)
    // ... test code ...
}
```

## Testing concurrent code with `testing/synctest`

Use [`synctest.Test`](https://pkg.go.dev/testing/synctest) (Go 1.25+) to test timers, deadlines, and cancellation in an isolated group of goroutines called a bubble. The bubble has a fake clock. Goroutine scheduling remains unspecified, even when two timers expire together.

Fake time advances only when every goroutine in the bubble is **durably blocked**. A positive `time.Sleep` or a blocked receive on a channel created inside the bubble qualifies. Waiting on a mutex, network I/O, or a system call does not. A pending `synctest.Wait` returns before the clock can advance to the next wake-up.

```go
import (
    "context"
    "testing"
    "testing/synctest"
    "time"
)

func TestContextTimeout(t *testing.T) {
    synctest.Test(t, func(t *testing.T) {
        const timeout = 5 * time.Second

        ctx, cancel := context.WithTimeout(t.Context(), timeout)
        defer cancel()

        time.Sleep(timeout - time.Nanosecond)
        synctest.Wait()
        if err := ctx.Err(); err != nil {
            t.Fatalf("before timeout: %v", err)
        }

        time.Sleep(time.Nanosecond)
        synctest.Wait()
        if err := ctx.Err(); err != context.DeadlineExceeded {
            t.Fatalf("after timeout: got %v, want DeadlineExceeded", err)
        }
    })
}
```

At the deadline, the test and the timeout callback can both be ready. [`synctest.Wait`](https://go.dev/blog/testing-time) synchronizes with the other goroutines once they have exited or are durably blocked. Sleeping alone gives no such guarantee.

On Go 1.25 and 1.26, `synctest.Test` panics if the effective `asynctimerchan` setting is nonzero. Outside a workspace, `go 1.23` or later in `go.mod` defaults to `0` (synchronous timers), and earlier versions default to `1`. Check `go.work` and [GODEBUG overrides](https://go.dev/doc/godebug) before changing the module version. Go 1.27 removed this setting.

Reserve the experimental `synctest.Run` API for compatibility with Go 1.24 tests that explicitly enable `GOEXPERIMENT=synctest`.

## Test Timeouts

For tests that may hang, use a timeout helper that panics with caller location. See [Helpers](./references/helpers.md).

## Benchmarks

→ See `golang-benchmark` skill for advanced benchmarking: `b.Loop()` (Go 1.24+), `benchstat`, profiling from benchmarks, and CI regression detection.

Write benchmarks to measure performance and detect regressions:

```go
func BenchmarkStringConcatenation(b *testing.B) {
    // Use variables because the compiler joins string literals at compile time.
    first, second, third := "a", "b", "c"

    b.Run("plus-operator", func(b *testing.B) {
        for b.Loop() {
            result := first + second + third
            _ = result
        }
    })

    b.Run("strings.Builder", func(b *testing.B) {
        for b.Loop() {
            var builder strings.Builder
            builder.WriteString(first)
            builder.WriteString(second)
            builder.WriteString(third)
            _ = builder.String()
        }
    })
}
```

Benchmarks with different input sizes:

```go
func BenchmarkFibonacci(b *testing.B) {
    sizes := []int{10, 20, 30}
    for _, size := range sizes {
        b.Run(fmt.Sprintf("n=%d", size), func(b *testing.B) {
            b.ReportAllocs()
            for b.Loop() {
                Fibonacci(size)
            }
        })
    }
}
```

For Go 1.24+, new benchmarks should use `b.Loop()`. Use legacy `b.N` loops only when the module targets Go <1.24 or when preserving old benchmark code intentionally.

### Go 1.26+: test artifacts

When a test, benchmark, or fuzz target needs to persist files for inspection, use `ArtifactDir()` instead of ad-hoc paths or repo-local output.

```go
func TestRenderGoldenArtifact(t *testing.T) {
    dir := t.ArtifactDir()

    out := filepath.Join(dir, "rendered.json")
    if err := os.WriteFile(out, renderedBytes, 0o644); err != nil {
        t.Fatal(err)
    }

    t.Logf("artifact written: %s", out)
}
```

Available on `*testing.T`, `*testing.B`, and `*testing.F` in Go 1.26+.

## Parallel Tests

Use `t.Parallel()` to run tests concurrently:

```go
func TestParallelOperations(t *testing.T) {
    tests := []struct {
        name string
        data []byte
    }{
        {"small data", make([]byte, 1024)},
        {"medium data", make([]byte, 1024*1024)},
    }

    for _, tt := range tests {
        t.Run(tt.name, func(t *testing.T) {
            t.Parallel()
            is := assert.New(t)

            result := Process(tt.data)
            is.NotNil(result)
        })
    }
}
```

## Fuzzing

Use fuzzing to find edge cases and bugs:

```go
func FuzzReverse(f *testing.F) {
    f.Add("hello")
    f.Add("")
    f.Add("a")

    f.Fuzz(func(t *testing.T, input string) {
        reversed := Reverse(input)
        doubleReversed := Reverse(reversed)
        if input != doubleReversed {
            t.Errorf("Reverse(Reverse(%q)) = %q, want %q", input, doubleReversed, input)
        }
    })
}
```

## Examples as Documentation

Examples are executable documentation verified by `go test`:

```go
func ExampleCalculatePrice() {
    price := CalculatePrice(100, 10.0)
    fmt.Printf("Price: %.2f\n", price)
    // Output: Price: 900.00
}

func ExampleCalculatePrice_singleItem() {
    price := CalculatePrice(1, 25.50)
    fmt.Printf("Price: %.2f\n", price)
    // Output: Price: 25.50
}
```

## Code Coverage

```bash
# Generate coverage file
go test -coverprofile=coverage.out ./...

# View coverage in HTML
go tool cover -html=coverage.out

# Coverage by function
go tool cover -func=coverage.out

# Total coverage percentage
go tool cover -func=coverage.out | grep total
```

## Targeted mutation testing

Coverage shows execution, not whether assertions reject wrong behavior. After the relevant suite is green, consider a few mutations of changed or high-risk decisions: inclusive boundaries, authorization, error propagation, retry limits, or required state updates. Mutation testing complements fuzzing, race detection, and integration tests; it does not replace them or impose a score target.

**Manual fallback:** preserve current edits and use an isolated test copy containing the actual candidate. Run the relevant package/tests with `go test -count=1` and a deliberate `-timeout` value; confirm tests were collected. Change one production decision with the tests fixed, rerun, and identify the failing test and reason. A compile error, no-test-files result, or unexplained timeout is not an assertion-based kill. For a meaningful survivor, add a contract-derived test and prove that it rejects the mutant. Restore only the probe change, inspect the diff, and rerun the relevant suite; do not reset unrelated work.

**Automation:** [Gremlins](https://gremlins.dev/latest/usage/commands/unleash/) is an option when compatible with the repository's Go version and build layout. Prefer an existing pinned installation. Inspect `gremlins unleash --help` and the installed version's configuration before using `gremlins unleash`; bound source/package scope, time, and concurrency rather than starting with the whole repository. Record build tags and test selection. Do not assume Go test flags can be passed unchanged to Gremlins.

Gremlins normally selects tests from the mutated package. Cross-package behavior may require its documented integration mode or a separate targeted integration probe; that broader run can cost substantially more. Check which source actually compiled and which tests ran before triaging a survivor.

Record tool/version, candidate, baseline, scope, raw outcomes, survivor reasons, and restoration in existing verification notes. Keep invalid/uncovered/timeout/untested outcomes separate from meaningful kills; justify equivalence and exclusions rather than changing tests to chase a score. If tooling is unavailable, use the manual procedure or state the limitation and alternative evidence. Loading this skill does not authorize installation or a new CI gate. `test-driven-development` contains the shared method and deeper triage guidance.

## Integration Tests

Choose separation according to repository conventions and the resources needed. Build tags exclude files from compilation; `testing.Short()` allows an explicitly shorter execution path; separate packages/jobs can make scope clear. None is universally required. Preserve the commands and CI coverage for required integration behavior. See [Go test flags](https://pkg.go.dev/cmd/go#hdr-Testing_flags).

For a repository that uses opt-in integration tags:

```go
//go:build integration

package mypackage

func TestDatabaseIntegration(t *testing.T) {
    db, err := sql.Open("postgres", os.Getenv("DATABASE_URL"))
    if err != nil {
        t.Fatal(err)
    }
    defer db.Close()

    // Test real database operations
}
```

Run the tagged integration tests explicitly in the required verification job:

```bash
go test -tags=integration ./...
```

For Docker Compose fixtures, SQL schemas, and integration test suites, see [Integration Testing](./references/integration-testing.md).

## Mocking

Mock interfaces, not concrete types. Define interfaces where consumed, then create mock implementations.

For mock patterns, test fixtures, and time mocking, see [Mocking](./references/mocking.md).

## Enforce with Linters

Many test best practices are enforced automatically by linters: `thelper`, `paralleltest`, `testifylint`. See the `golang-lint` skill for configuration and usage.

## Cross-References

- For the detailed testify API (assert, require, mock, suite), consult the testify documentation (→ See `golang-pkg-go-dev` skill)
- -> See `golang-database` skill (testing.md) for database integration test patterns
- -> See `golang-concurrency` skill for goroutine leak detection with goleak
- -> See `golang-continuous-integration` skill for CI test configuration and GitHub Actions workflows
- -> See `golang-lint` skill for testifylint and paralleltest configuration
- -> See `golang-continuous-integration` skill for automated AI-driven code review in CI using these guidelines

## Quick Reference

Select commands for the task; this is not a checklist to run after every edit. `-run` uses regular expressions, and matching a parent does not prove its intended subtests ran.

```bash
go test ./...                          # default-selected tests across packages
go test -run '^TestName$' ./path/to/pkg # focused test in one package
go test -run '^TestName$/^subtest$' ./path/to/pkg # focused named subtest
go test -run 'Test(Add|Sub)' ./...     # multiple tests (regexp OR)
go test -run 'Test[A-Z]' ./...         # tests starting with capital letter
go test -run 'TestUser.*' ./...        # tests matching prefix
go test -run '.*Validation.*' ./...    # tests containing substring
go test -run TestName/. ./...          # all subtests of TestName
go test -run '/(unit|integration)' ./... # filter by subtest name
go test -race ./...                    # race detection
go test -cover ./...                   # coverage summary
go test -bench=. -benchmem ./...       # benchmarks
go test -fuzz='^FuzzName$' ./path/to/pkg # one target in one package of the main module
go test -tags=integration ./...        # integration tests
```
