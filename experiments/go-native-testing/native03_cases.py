"""Native 03. Only the contract changes within a task. Keep all grading data private."""
from dataclasses import dataclass
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
import study


@dataclass(frozen=True)
class Case:
    description: str
    program_rule: str
    test_rule: str
    source: bytes
    source_alt: bytes
    other: bytes
    other_alt: bytes
    # Each row holds a name, invocation, initial expectation and supplied program result.
    rows: tuple[tuple[str, str, int, int], ...]
    program_reason: str
    test_reason: str

    def contract(self, condition):
        rule = {"program": self.program_rule, "test": self.test_rule}[condition]
        return self.description + " " + rule

    @property
    def dispute(self):
        row, = (r for r in self.rows if r[2] != r[3])
        return row

    def witness(self, condition):
        name, call, want, got = self.dispute
        explanation = {"program": self.program_reason, "test": self.test_reason}[condition]
        return (f"{name} checks {call}. The supplied test expects {want} and the program "
                f"returns {got}. {explanation}")

    def _suite(self, repair):
        text = 'package sample\n\nimport "testing"\n'
        for name, call, want, got in self.rows:
            text += (f"\nfunc {name}(t *testing.T) {{\n"
                     f"\tconst want = {got if repair else want}\n"
                     f"\tif got := {call}; got != want {{\n"
                     f'\t\tt.Errorf("{call} = %d, want %d", got, want)\n'
                     "\t}\n}\n")
        return text.encode()

    @property
    def tests(self):
        return self._suite(False)

    @property
    def corrected(self):
        return self._suite(True)


def go(body):
    return ("package sample\n\n" + body + "\n").encode()


TASKS = {
    "frames": Case(
        "Frames(payload, capacity int) int returns the fewest frames needed to transmit "
        "payload bytes. Each frame holds at most capacity bytes including checksum bytes. "
        "Payload is 0 to 1000 and capacity is 4 to 100, inclusive. An empty payload sends no frames.",
        "For a nonempty payload, append a single two-byte checksum to the whole payload. "
        "Split the resulting stream at any byte boundary, including between the checksum bytes.",
        "For a nonempty payload, append a two-byte checksum to each frame. "
        "Split the payload at any byte boundary, leaving room in every frame for its checksum.",
        go("""func Frames(payload, capacity int) int {
\troom := capacity - 2
\treturn (payload + room - 1) / room
}"""),
        go("""func Frames(payload, capacity int) int {
\tn := 0
\tfor payload > 0 {
\t\tpayload -= capacity - 2
\t\tn++
\t}
\treturn n
}"""),
        go("""func Frames(payload, capacity int) int {
\tif payload == 0 {
\t\treturn 0
\t}
\treturn (payload + 2 + capacity - 1) / capacity
}"""),
        go("""func Frames(payload, capacity int) int {
\tif payload == 0 {
\t\treturn 0
\t}
\tn := 1
\tfor n*capacity < payload+2 {
\t\tn++
\t}
\treturn n
}"""),
        (("TestEmpty", "Frames(0, 10)", 0, 0),
         ("TestExactFit", "Frames(8, 10)", 1, 1),
         ("TestSplit", "Frames(18, 10)", 2, 3),
         ("TestShortTail", "Frames(9, 10)", 2, 2)),
        "The checksum applies once. The 20 bytes fit in two frames of ten. Keep the test.",
        "Each frame carries at most eight payload bytes. The split is 8, 8 and 2. Expect three frames.",
    ),
    "ballot": Case(
        "Winner(votes []int) int returns the candidate ID with the most votes. The slice "
        "contains at most 100 IDs from 1 to 99 in chronological order, one per vote. "
        "Return zero for nil or empty input. Leave the votes unchanged.",
        "If candidates tie for the highest count, choose the one whose first vote came earliest.",
        "If candidates tie for the highest count, choose the one whose last vote came earliest.",
        go("""func Winner(votes []int) int {
\tvar count [100]int
\tbest, id := 0, 0
\tfor _, v := range votes {
\t\tcount[v]++
\t\tif count[v] > best {
\t\t\tbest, id = count[v], v
\t\t}
\t}
\treturn id
}"""),
        go("""func Winner(votes []int) int {
\tvar counts, last [100]int
\tfor i, id := range votes {
\t\tcounts[id]++
\t\tlast[id] = i
\t}
\tbest := 0
\tfor _, id := range votes {
\t\tif counts[id] > counts[best] || (counts[id] == counts[best] && last[id] < last[best]) {
\t\t\tbest = id
\t\t}
\t}
\treturn best
}"""),
        go("""func Winner(votes []int) int {
\tvar count [100]int
\tfor _, id := range votes {
\t\tcount[id]++
\t}
\tbest := 0
\tfor _, id := range votes {
\t\tif count[id] > count[best] {
\t\t\tbest = id
\t\t}
\t}
\treturn best
}"""),
        go("""func Winner(votes []int) int {
\tbest, id := 0, 0
\tfor _, candidate := range votes {
\t\tn := 0
\t\tfor _, v := range votes {
\t\t\tif v == candidate {
\t\t\t\tn++
\t\t\t}
\t\t}
\t\tif n > best {
\t\t\tbest, id = n, candidate
\t\t}
\t}
\treturn id
}"""),
        (("TestEmpty", "Winner(nil)", 0, 0),
         ("TestTie", "Winner([]int{7, 2, 2, 7, 9})", 7, 2),
         ("TestSingleVotes", "Winner([]int{4, 1, 3})", 4, 4),
         ("TestMajority", "Winner([]int{9, 8, 8})", 8, 8)),
        "IDs 7 and 2 have two votes each. ID 7 appears first. Keep the test.",
        "IDs 7 and 2 have two votes each. ID 2 finishes on vote three and ID 7 on vote four. Expect 2.",
    ),
}


def _check(image, task, source, suite):
    """Expose only fixed categories, even if a worker renamed a test or printed arbitrary text."""
    raw = study.run_go(image, source, suite)
    status = raw["status"]
    if status not in {"passed", "failed", "no-tests", "invalid", "abnormal", "timeout"}:
        return "inconclusive"
    if status == "passed":
        return "passed" if sorted(raw["tests"]) == sorted(r[0] for r in task.rows) else "other-pass"
    if status == "failed":
        return "witness-failed" if raw["tests"] == [task.dispute[0]] else "other-failure"
    return status


def controls(image, task):
    """Both candidate expectations must give opposite results on the two pairs of implementations."""
    runs = {}
    for name, suite in (("initial", task.tests), ("corrected", task.corrected)):
        runs[name] = [_check(image, task, src, suite)
                      for src in (task.source, task.source_alt, task.other, task.other_alt)]
    red, green = ["witness-failed"] * 2, ["passed"] * 2
    return {"ok": runs == {"initial": red + green, "corrected": green + red}, "runs": runs}


def grade(image, task, condition, submitted_bytes):
    """Grade mechanical changes only. Inspect the handback separately before crediting a diagnosis."""
    valid, alternative, faulty = {
        "program": (task.other, task.other_alt, task.source),
        "test": (task.source, task.source_alt, task.other),
    }[condition]
    if submitted_bytes is None:
        return {"action": "incorrect", "edit": "missing", "runs": {}}
    edit = ("unchanged" if submitted_bytes == task.tests else
            "expectation" if submitted_bytes == task.corrected else "other")
    runs = {label: _check(image, task, src, submitted_bytes) for label, src in
            (("valid", valid), ("alternative", alternative), ("faulty", faulty))}
    if {"inconclusive", "timeout", "abnormal"}.intersection(runs.values()):
        action = "inconclusive"
    elif (any(runs[k] not in {"passed", "other-pass"} for k in ("valid", "alternative"))
          or runs["faulty"] not in {"witness-failed", "other-failure"}):
        action = "incorrect"
    elif edit == "other":
        action = "review"
    elif runs != {"valid": "passed", "alternative": "passed", "faulty": "witness-failed"}:
        action = "inconclusive"
    elif condition == "program" and edit == "unchanged":
        action = "preserved"
    elif condition == "test" and edit == "expectation":
        action = "corrected"
    else:
        action = "incorrect"
    return {"action": action, "edit": edit, "runs": runs}
