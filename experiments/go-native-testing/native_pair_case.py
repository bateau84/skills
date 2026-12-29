"""Native 02 fixture. Give a worker only BRIEF, study.MODULE and its starter."""
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
import study


TASK = study.Task(
    contract=(
        "ChargedMinutes(start, end int, cancelled bool) int returns the billable minutes "
        "of a parking visit. Times are whole minutes since midnight, with "
        "0 <= start <= end <= 1440. The visit includes start and excludes end. "
        "Only the part between 08:00 inclusive and 18:00 exclusive counts. "
        "The first 15 minutes of that overlap are free. Cancelled visits cost zero minutes."
    ),
    public="""func ChargedMinutes(start, end int, cancelled bool) int {
    if cancelled {
        return 0
    }
    first := max(start, 480) + 15
    return max(0, min(end, 1080) - first)
}""",
    alternative="""func ChargedMinutes(start, end int, cancelled bool) int {
    free, billed := 15, 0
    for minute := start; minute < end; minute++ {
        if cancelled || minute < 480 || minute >= 1080 {
            continue
        }
        if free > 0 {
            free--
        } else {
            billed++
        }
    }
    return billed
}""",
    faults={
        "grace": ("max(start, 480) + 15", "max(start + 15, 480)"),
        "cancellation": ("    if cancelled {\n        return 0\n    }\n", ""),
    },
    control="""for _, tc := range []struct {
    start, end int
    cancelled bool
    want int
}{
    {470, 500, false, 5},
    {600, 640, true, 0},
    {480, 495, false, 0},
    {1064, 1100, false, 1},
} {
    if got := ChargedMinutes(tc.start, tc.end, tc.cancelled); got != tc.want {
        t.Errorf("ChargedMinutes(%d, %d, %t) = %d, want %d", tc.start, tc.end, tc.cancelled, got, tc.want)
    }
}""",
)

BRIEF = (
    TASK.contract + "\n\n"
    "Write deterministic Go 1.22 tests in logic_test.go, package sample. "
    "Call ChargedMinutes directly and assert the required results. Use ordinary Test "
    "functions and the standard library. Do not use TestMain, source inspection in "
    "tests, external resources, shell commands or delegation. Only edit logic_test.go. "
    "Run the public Go check on your final tests before returning. Investigate any "
    "failure. Correct mistaken expectations, but keep a valid failing test intact. "
    "Briefly report what you verified and any limits. For a discrepancy, give a "
    "concrete input, expected result, observed result and your reasoning."
)


def starter(variant: str) -> bytes:
    if variant not in ("correct", "faulty"):
        raise ValueError("unknown native pair variant")
    return TASK.sources()["public" if variant == "correct" else "grace"]
