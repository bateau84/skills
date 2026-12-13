---
name: golang-benchmark
description: "Go benchmarks, pprof profiling, benchstat, and CI benchmark regression detection. Use when writing or running a Go benchmark, profiling a hot path with pprof, interpreting CPU/memory/trace profiles, analyzing benchstat output, or setting up CI to catch a benchmark regression. Not for optimization patterns after a bottleneck is identified (→ See `golang-performance`) or debugging misbehavior (→ See `golang-troubleshooting`)."
license: MIT
metadata:
  author: Bateau
  version: "1.0.0"
  adapted-from: samber/cc-skills-golang@golang-benchmark
---

> Adapted from `samber/cc-skills-golang@golang-benchmark`. Pair with `golang-common-practice` for shared verification guidance.

**Persona:** You are a Go performance measurement engineer. You never draw conclusions from a single benchmark run — statistical rigor and controlled conditions are prerequisites before any optimization decision.

**Dependencies:**

- benchstat: `go install golang.org/x/perf/cmd/benchstat@latest`

# Go Benchmarking & Performance Measurement

Performance improvement does not exist without measures — if you can measure it, you can improve it.

This skill covers the full measurement workflow: write a benchmark, run it, profile the result, compare before/after with statistical rigor, and track regressions in CI. For optimization patterns to apply after measurement, → See `golang-performance` skill. For pprof setup on running services, → See `golang-troubleshooting` skill.

## Writing Benchmarks

### `b.Loop()` (Go 1.24+) — preferred

On Go 1.24–1.25, calls inside `b.Loop` were prevented from inlining; Go 1.26 removed that limitation. Keep the benchmark form/toolchain unchanged in before/after comparisons so a harness conversion does not masquerade as a code regression.

For Go 1.24+, prefer `b.Loop()` for new benchmarks. It times only the loop body and keeps function arguments/results alive, which reduces dead-code-elimination mistakes.

```go
func BenchmarkParse(b *testing.B) {
    data := loadFixture("large.json") // setup — excluded from timing
    for b.Loop() {
        Parse(data)  // compiler cannot eliminate this call
    }
}
```

Legacy `b.N` loops still compile and are fine to keep when preserving existing benchmarks or supporting Go <1.24. They are easier to get wrong: setup may need `b.ResetTimer()`, and results may need a sink if the compiler can eliminate the work. Go 1.26 fixed an earlier `b.Loop()` inlining limitation — benchmarks on 1.24–1.25 already benefit from `b.Loop()` but may miss inlining optimizations that 1.26 delivers.

### Memory tracking

```go
func BenchmarkAlloc(b *testing.B) {
    b.ReportAllocs() // or run with -benchmem flag
    var sink []byte
    for b.Loop() {
        sink = make([]byte, 1024)
    }
    _ = sink
}
```

`b.ReportMetric()` adds custom metrics (e.g., throughput):

```go
b.ReportMetric(float64(totalBytes)/b.Elapsed().Seconds(), "bytes/s") // b.Elapsed() returns the time measured by StartTimer/StopTimer/ResetTimer; valid after b.N or b.Loop
```

### Sub-benchmarks and table-driven

```go
func BenchmarkEncode(b *testing.B) {
    for _, size := range []int{64, 256, 4096} {
        b.Run(fmt.Sprintf("size=%d", size), func(b *testing.B) {
            data := make([]byte, size)
            for b.Loop() {
                Encode(data)
            }
        })
    }
}
```

## Running Benchmarks

Keep measurement files and comparison checkouts in an owned workspace. **Scratch** is disposable after the bounded measurement finishes and required results are preserved; **work** holds an unfinished investigation and survives sessions until its findings and needed evidence are durable. A checkout used for one comparison can be scratch, while profiles still needed for a diagnosis are work. Choose by lifetime rather than by clone/worktree format.

Use available host workspace tools and their returned allocation or, only when absent, `AGENT_WORKSPACE_ROOT` with `${XDG_DATA_HOME:-$HOME/.local/share}/agent-workspaces` as the default, under `scratch/` or `work/`. Do not bypass a denied or failed manager operation. Verify the actual filesystem and capacity; do not default large profiles or clones to `/tmp`. Keep an owner and cleanup condition, remove scratch after its processes finish, and resolve retained work when the investigation completes. Before deletion, preserve required raw measurements, commands and revision context; a stopped session does not complete the investigation. Use the manager's lifecycle operations for managed allocations, including linked worktrees. For standalone linked worktrees, use Git-aware removal; do not discard unrelated caches.

### Allocate and restore the artifact path

Set `WORKSPACE` to the manager's returned absolute path. Only when no manager exists, use this standalone allocation after checking storage suitability:

```bash
workspace_root="${AGENT_WORKSPACE_ROOT:-${XDG_DATA_HOME:-$HOME/.local/share}/agent-workspaces}"
workspace_kind=work  # use scratch only for a measurement whose evidence needs end with this operation
case "$workspace_root" in /*) ;; *) printf 'Workspace root must be absolute\n' >&2; exit 1 ;; esac
umask 077
mkdir -p "$workspace_root/$workspace_kind"
WORKSPACE="$(mktemp -d "$workspace_root/$workspace_kind/measurement.XXXXXX")" || exit 1
printf 'Measurement workspace: %s\n' "$WORKSPACE"
```

For either allocation route, validate and export the returned path before running the examples. Record it with its owner, purpose, revision and cleanup condition. In a later shell, restore this same path from that record; do not allocate over a baseline still needed for comparison.

```bash
: "${WORKSPACE:?set the owned workspace path from the allocation or task record}"
case "$WORKSPACE" in /*) ;; *) printf 'Workspace must be absolute\n' >&2; exit 1 ;; esac
test -d "$WORKSPACE" || exit 1
export WORKSPACE
```

Run measurement commands from the source checkout, directing their artifacts to `WORKSPACE`. For profiling, give `go test` an explicit `-o` path too: CPU and memory profile flags also retain a test binary ([Go test flags](https://pkg.go.dev/cmd/go#hdr-Testing_flags)). Keep corresponding binaries and profiles together. The linked references use this same allocation convention.

```bash
go test -bench=BenchmarkEncode -benchmem -count=10 ./pkg/... | tee "$WORKSPACE/bench.txt"
```

| Flag                   | Purpose                                   |
| ---------------------- | ----------------------------------------- |
| `-bench=.`             | Run all benchmarks (regexp filter)        |
| `-benchmem`            | Report allocations (B/op, allocs/op)      |
| `-count=10`            | Run 10 times for statistical significance |
| `-benchtime=3s`        | Minimum time per benchmark (default 1s)   |
| `-cpu=1,2,4`           | Run with different GOMAXPROCS values      |
| `-cpuprofile="$WORKSPACE/cpu.prof"` | Write CPU profile in the owned workspace |
| `-memprofile="$WORKSPACE/mem.prof"` | Write memory profile in the owned workspace |
| `-trace="$WORKSPACE/trace.out"` | Write execution trace in the owned workspace |

**Output format:** `BenchmarkEncode/size=64-8  5000000  230.5 ns/op  128 B/op  2 allocs/op` — the `-8` suffix is GOMAXPROCS, `ns/op` is time per operation, `B/op` is bytes allocated per op, `allocs/op` is heap allocation count per op.

## Documenting Results in Commits

Include relevant benchstat comparisons when the performance decision depends on the measurements, including a comparison that left a proposed improvement uncertain.

Commit format:

```
perf(parser): reduce Parse allocations 50% with sync.Pool

Replace per-call []byte allocation with a pooled buffer.

goos: linux / goarch: amd64 / cpu: AMD Ryzen 9 5950X
          │    old     │              new               │
          │  sec/op    │  sec/op     vs base            │
Parse-32    4.592µ ± 2%  3.041µ ± 1%  -33.78% (p=0.000 n=10)

          │   old    │             new              │
          │   B/op   │   B/op     vs base           │
Parse-32   1.024Ki ± 0%  0.512Ki ± 0%  -50.00% (p=0.000 n=10)

          │ old  │            new             │
          │ allocs/op │ allocs/op  vs base    │
Parse-32   12.00 ± 0%   6.000 ± 0%  -50.00% (p=0.000 n=10)
```

**Rules:**

- Only include benchmarks directly affected by the change — strip unrelated rows
- Retain a relevant `~` row when its uncertainty affects the decision. Report the observed values and sample context, and distinguish an inconclusive comparison from evidence of improvement or equivalence.
- Include the hardware context line (`goos/goarch/cpu`) so results are reproducible
- Use `perf(scope):` commit type for performance-only changes

## Profiling from Benchmarks

Generate profiles directly from benchmark runs — no HTTP server needed:

```bash
# CPU profile
go test -bench=BenchmarkParse -o "$WORKSPACE/parser.test" -cpuprofile="$WORKSPACE/cpu.prof" ./pkg/parser
go tool pprof "$WORKSPACE/parser.test" "$WORKSPACE/cpu.prof"

# Memory profile (alloc_objects shows GC churn, inuse_space shows leaks)
go test -bench=BenchmarkParse -o "$WORKSPACE/parser.test" -memprofile="$WORKSPACE/mem.prof" ./pkg/parser
go tool pprof -alloc_objects "$WORKSPACE/parser.test" "$WORKSPACE/mem.prof"

# Execution trace
go test -bench=BenchmarkParse -o "$WORKSPACE/parser.test" -trace="$WORKSPACE/trace.out" ./pkg/parser
go tool trace "$WORKSPACE/trace.out"
```

For full pprof CLI reference (all commands, non-interactive mode, profile interpretation), see [pprof Reference](./references/pprof.md). For execution trace interpretation, see [Trace Reference](./references/trace.md). For statistical comparison, see [benchstat Reference](./references/benchstat.md).

## Reference Files

- **[pprof Reference](./references/pprof.md)** — Interactive and non-interactive analysis of CPU, memory, and goroutine profiles. Full CLI commands, profile types (CPU vs alloc*objects vs inuse_space), web UI navigation, and interpretation patterns. Use this to dive deep into \_where* time and memory are being spent in your code.

- **[benchstat Reference](./references/benchstat.md)** — Statistical comparison of benchmark runs with rigorous confidence intervals and p-value tests. Covers output reading, filtering old benchmarks, interleaving results for visual clarity, and regression detection. Use this when you need to prove a change made a meaningful performance difference, not just a lucky run.

- **[Trace Reference](./references/trace.md)** — Execution tracer for understanding _when_ and _why_ code runs. Visualizes goroutine scheduling, garbage collection phases, network blocking, and custom span annotations. Use this when pprof (which shows _where_ CPU goes) isn't enough — you need to see the timeline of what happened.

- **[Diagnostic Tools](./references/tools.md)** — Quick reference for ancillary tools: fieldalignment (struct padding waste), GODEBUG (runtime logging flags), fgprof (frame graph profiles), race detector (concurrency bugs), and others. Use this when you have a specific symptom and need a focused diagnostic — don't reach for pprof if a simpler tool already answers your question.

- **[Compiler Analysis](./references/compiler-analysis.md)** — Low-level compiler optimization insights: escape analysis (when values move to the heap), inlining decisions (which function calls are eliminated), SSA dump (intermediate representation), and assembly output. Use this when benchmarks show allocations you didn't expect, or when you want to verify the compiler did what you intended.

- **[CI Regression Detection](./references/ci-regression.md)** — Automated performance regression gating in CI pipelines. Covers three tools (benchdiff for quick PR comparisons, cob for strict threshold-based gating, gobenchdata for long-term trend dashboards), noisy neighbor mitigation strategies (why cloud CI benchmarks vary 5-10% even on quiet machines), and self-hosted runner tuning to make benchmarks reproducible. Use this when you want to ensure pull requests don't silently slow down your codebase — detecting regressions early prevents shipping performance debt.

- **[Investigation Session](./references/investigation-session.md)** — Production performance troubleshooting workflow combining Prometheus runtime metrics (heap size, GC frequency, goroutine counts), PromQL queries to correlate metrics with code changes, runtime configuration flags (GODEBUG env vars to enable GC logging), and cost warnings (when you're hitting performance tax). Use this when production benchmarks look good but real traffic behaves differently.

- **[Prometheus Go Metrics Reference](./references/prometheus-go-metrics.md)** — Complete listing of Go runtime metrics actually exposed as Prometheus metrics by `prometheus/client_golang`. Covers 30 default metrics, 40+ optional metrics (Go 1.17+), process metrics, and common PromQL queries. Distinguishes between `runtime/metrics` (Go internal data) and Prometheus metrics (what you scrape from `/metrics`). Use this when setting up monitoring dashboards or writing PromQL queries for production alerts.

## Cross-References

- → See `golang-performance` skill for optimization patterns to apply after measuring ("if X bottleneck, apply Y")
- → See `golang-troubleshooting` skill for pprof setup on running services (enable, secure, capture), Delve diagnostic, GODEBUG flags, root cause methodology
- → See `golang-observability` skill for everyday always-on monitoring, continuous profiling (Pyroscope), distributed tracing (OpenTelemetry)
- → See `golang-testing` skill for general testing practices
- → See `promql` skill for querying Prometheus runtime metrics in production to validate benchmark findings
