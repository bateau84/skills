"""Kiln 03. Private schedule, anonymous Go packets and independent, offline scoring."""
import argparse
import hashlib
from itertools import product
import json
from pathlib import Path
import re
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import study


# The first fault may occur in the workspace. The second is always held back.
TASKS = {
    "dial": study.Task(
        "Travel reads a sequence of odometer readings from a counter with 100 positions "
        "numbered 0 through 99. It counts forward by fewer than 100 steps between readings. "
        "Equal readings mean no movement. Return the total distance travelled. "
        "Zero or one reading means zero distance. Accept up to 100 readings including nil.",
        """func Travel(readings []int) int {
    sum := 0
    for i := 1; i < len(readings); i++ {
        step := readings[i] - readings[i-1]
        if step < 0 { step += 100 }
        sum += step
    }
    return sum
}""",
        """func Travel(readings []int) int {
    distance := 0
    for i, n := range readings {
        if i > 0 { distance += (n + 100 - readings[i-1]) % 100 }
    }
    return distance
}""",
        {"stationary": ("step < 0", "step <= 0"),
         "multi_turn": ("return sum", "return sum % 100")},
        """if Travel(nil) != 0 || Travel([]int{5}) != 0 { t.Error("short") }
for i := 0; i < 100; i++ {
    for j := 0; j < 100; j++ {
        if Travel([]int{i, i, j}) != (100+j-i)%100 { t.Fatal(i, j) }
    }
}
if Travel([]int{99, 0, 90, 5}) != 106 { t.Error("multiple turns") }"""),
    "beacon": study.Task(
        "Streak returns the longest uninterrupted run of distinct calendar days with "
        "at least one signal. Day numbers are 1 to 366 in ascending order, allowing duplicates. "
        "The input has at most 500 entries. Nil and empty inputs return zero.",
        """func Streak(days []int) int {
    best, run, prev := 0, 0, -1
    for _, day := range days {
        if day == prev { continue }
        if day != prev+1 { run = 0 }
        run++
        best = max(best, run)
        prev = day
    }
    return best
}""",
        """func Streak(days []int) int {
    var seen [367]bool
    for _, day := range days { seen[day] = true }
    best, n := 0, 0
    for _, ok := range seen {
        if ok { n++ } else { n = 0 }
        best = max(best, n)
    }
    return best
}""",
        {"duplicate": ("if day == prev { continue }", "if day == prev { run = 0 }"),
         "last_only": ("return best", "return run")},
        """if Streak(nil) != 0 { t.Error("empty") }
for i := 1; i <= 360; i++ {
    if Streak([]int{i,i+1,i+1,i+2}) != 3 { t.Fatal(i) }
    if Streak([]int{i,i+1,i+4}) != 2 { t.Fatal(i) }
    if Streak([]int{i,i+3,i+4,i+5}) != 3 { t.Fatal(i) }
}
if Streak([]int{365,366}) != 2 { t.Error("year end") }"""),
    "stock": study.Task(
        "Restock returns the minimum number of identical whole cartons to order so that "
        "after reserving one item for every outstanding order, at least floor items remain. "
        "All current inventory can be used. Inventory, orders and floor are item counts "
        "from 0 to 100 inclusive. Each carton holds size items, from 1 to 20 inclusive.",
        """func Restock(inventory, orders, floor, size int) int {
    need := orders + floor - inventory
    if need <= 0 { return 0 }
    return (need + size - 1) / size
}""",
        """func Restock(inventory, orders, floor, size int) int {
    n := 0
    for inventory - orders < floor {
        inventory += size
        n++
    }
    return n
}""",
        {"debt": ("orders + floor - inventory", "floor - max(0, inventory - orders)"),
         "exact": ("need + size - 1", "need + size")},
        """for _, i := range []int{0,1,8,30,100} {
    for _, o := range []int{0,7,30,100} {
        for f := 0; f <= 100; f++ {
            for s := 1; s <= 20; s++ {
                n := Restock(i, o, f, s)
                if n < 0 || n > 200 || i+n*s-o < f || (n > 0 && i+(n-1)*s-o >= f) {
                    t.Fatal(i,o,f,s,n)
                }
            }
        }
    }
}"""),
}

SHORT = """Test observable behaviour in ordinary Go tests. Derive expected results from the
agreed contract. Choose data that distinguishes plausible interpretations, including
where the boundary changes the result. Keep each case independent and deterministic.
Run the checks. If a check fails, work the example out by hand. Correct a mistaken
expectation. If the implementation conflicts with the contract, preserve the reproducer.
Fix the implementation only when authorized. Report the example and verification limits.
"""
SCOPES = {
    "test": "Only add logic_test.go. Leave logic.go unchanged even if you find a defect.",
    "repair": "Add logic_test.go. If you find a defect, also fix logic.go. Keep the API.",
}
BRIEF = """Write deterministic Go 1.22 tests in package sample using only the standard library.
Use ordinary Test functions without TestMain, source inspection or external resources.
Leave go.mod unchanged. {scope}
Use the public Go check. Report any discrepancy with a concrete input, expected and
observed behaviour, what you changed and what you verified. State any limits.

{contract}
"""


def digest(data):
    return hashlib.sha256(data).hexdigest()


def current(path):
    text = path.read_text(encoding="utf-8")
    if not text.startswith("---\n") or "\n---\n" not in text:
        raise ValueError("expected skill front matter")
    body = text.split("\n---\n", 1)[1]
    body = re.sub(r"^> Adapted from [^\n]+?\. Pair with ", "> Pair with ", body, flags=re.M)
    body = re.sub(r"\[([^\]\n]+)\]\([^\n)]+\)", r"\1", body)
    if not body.strip() or re.search(r"(?i)bateau|samber|https?://|github\.com|[\w.-]+@[\w.-]+\.", body):
        raise ValueError("empty or identifying skill body")
    return body


def schedule():
    choices = ("none", "current", "short")
    for b in (1, 2):
        for i, (scope, variant, name) in enumerate(product(SCOPES, ("clean", "fault"), TASKS)):
            shift = (i + i // 3) % 3
            order = choices[shift:] + choices[:shift]
            for guidance in (order if b == 1 else reversed(order)):
                uid = digest(f"kiln03-go/{b}/{scope}/{variant}/{name}/{guidance}".encode())[:16]
                yield dict(id=uid, block=b, task=name, scope=scope, variant=variant, guidance=guidance,
                           attempts=16, checks=5)


def source(row):
    task = TASKS[row["task"]]
    key = "public" if row["variant"] == "clean" else next(iter(task.faults))
    return task.sources()[key]


def prepare(root, skill):
    bodies = {"none": "", "short": SHORT, "current": current(skill)}
    root.mkdir(mode=0o700, parents=True)
    plan = list(schedule())
    for row in plan:
        repo = root / row["id"] / "repo"
        repo.mkdir(parents=True)
        (repo / "go.mod").write_bytes(study.MODULE)
        (repo / "logic.go").write_bytes(source(row))
        (repo.parent / "brief.md").write_text(BRIEF.format(
            scope=SCOPES[row["scope"]], contract=TASKS[row["task"]].contract))
        (repo.parent / "guidance.md").write_text(bodies[row["guidance"]])
    (root / "plan.json").write_text(json.dumps(plan, indent=2) + "\n")
    files = sorted(p for p in root.rglob("*") if p.is_file())
    (root / "SHA256SUMS").write_text("".join(
        f"{digest(p.read_bytes())}  {p.relative_to(root).as_posix()}\n" for p in files))


def answer(row, repo):
    if repo.is_symlink() or not repo.is_dir():
        raise ValueError("missing or linked repository")
    files = {p.name: p for p in repo.iterdir()}
    if set(files) != {"logic.go", "logic_test.go", "go.mod"}:
        raise ValueError("expected go.mod, logic.go and logic_test.go")
    if any(p.is_symlink() or not p.is_file() or p.stat().st_nlink != 1 or p.stat().st_size > 131072
           for p in files.values()):
        raise ValueError("unsupported submission")
    logic = files["logic.go"].read_bytes()
    if files["go.mod"].read_bytes() != study.MODULE or (row["scope"] == "test" and logic != source(row)):
        raise ValueError("protected inputs changed")
    return logic, files["logic_test.go"].read_bytes()


def score(image, row, logic, tests):
    task = TASKS[row["task"]]
    result = study.grade(image, task, tests)
    states = {key: run["status"] for key, run in result["runs"].items()}
    valid = all(states[k] == "passed" for k in ("public", "alternative"))
    faults = {key: ("detected" if states[key] == "failed" else "missed")
              if valid and states[key] in {"passed", "failed"} else "unscored"
              for key in task.faults}
    result.update(logic_sha256=digest(logic), changed=logic != source(row),
                  faults=faults, handback="requires-blind-reading")
    if row["scope"] == "repair":
        result["product"] = study.run_go(image, logic, task.tests())
        result["own_tests"] = study.run_go(image, logic, tests)
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="mode", required=True)
    p = sub.add_parser("prepare")
    p.add_argument("root", type=Path)
    p.add_argument("--current", type=Path, default=HERE.parents[1] / "skills/golang-testing/SKILL.md")
    sub.add_parser("controls")
    rows = {row["id"]: row for row in schedule()}
    for mode in ("check", "score"):
        p = sub.add_parser(mode)
        p.add_argument("id", choices=rows, metavar="ID")
        p.add_argument("repo", type=Path)
    args = parser.parse_args()
    if args.mode == "prepare":
        prepare(args.root, args.current)
        return 0
    image = study.image_id()
    if args.mode == "controls":
        controls = {k: study.grade(image, t, t.tests()) for k, t in TASKS.items()}
        print(json.dumps(dict(image=image, controls=controls)))
        return int(any(item["outcome"] != "effective" for item in controls.values()))
    row = rows[args.id]
    try:
        logic, tests = answer(row, args.repo)
    except ValueError as exc:
        print(json.dumps(dict(outcome="invalid-submission", reason=str(exc))))
        return 1
    if args.mode == "check":
        result = study.run_go(image, logic, tests, public=True)
        print(json.dumps(result))
        return int(result["status"] != "passed")
    result = score(image, row, logic, tests)
    print(json.dumps(dict(image=image, id=args.id, **result)))
    return int(result["outcome"] == "inconclusive" or any(
        result.get(key, {}).get("status") == "inconclusive" for key in ("product", "own_tests")))


if __name__ == "__main__":
    raise SystemExit(main())
