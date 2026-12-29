"""Prepare or verify a private, test-only Go study. No worker or Go execution."""
import argparse
import json
from pathlib import Path
import re
import secrets
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import kiln03 as k


# golang-testing 1.2.0 as frozen for this study (05793699f4e8af00b51210bbf717ade421514a99),
# kept here because the live skill file has moved on.
CURRENT = HERE / "frozen-golang-testing-1.2.0.md"
SOURCE_SHA256 = "26e1ba96ade4a7ac8d3eda9a504167a827d6dbeae85940c3d41350dd98464b90"
BODY_SHA256 = "225af3daac2816409dd642267f53eabf0bcd4b8d743278730622fef5d490b2ee"
ADDITION = (
    "A failing check is unfinished work. Before you report, work out the failing case "
    "by hand from the contract. If the test is wrong, correct it and check again. "
    "If the program is wrong, keep the test and report the program's defect with that input."
)
ARMS = ("none", "current", "short", "current_plus")
PROTOCOL = ("REDUCED.md", "reduced.py", "kiln03.py", "study.py", "neutral.py")


def schedule(seed):
    if not isinstance(seed, str) or not re.fullmatch("[0-9a-f]{64}", seed):
        raise ValueError("invalid private seed")

    def rank(label):
        return k.digest(f"reduced-go-v1/{seed}/{label}".encode())

    arms = sorted(ARMS, key=rank)
    tasks = sorted(k.TASKS, key=rank)
    variants = sorted(("clean", "fault"), key=rank)
    if set(tasks) != {"dial", "beacon", "stock"}:
        raise ValueError("unexpected module set")
    # Alternate starters. Each module returns after three quartets. Within
    # either starter type an arm never occupies the same position twice.
    for i, shift in enumerate((0, 1, 2, 3, 3, 0)):
        name, variant = tasks[i % 3], variants[i % 2]
        for offset in (0, 1, 3, 2):
            arm = arms[(shift + offset) % 4]
            uid = rank(f"packet/{name}/{variant}/{arm}")[:24]
            yield dict(id=uid, block=1, task=name, scope="test", variant=variant,
                       guidance=arm, attempts=16, checks=5)


def encoded(obj):
    return (json.dumps(obj, sort_keys=True, indent=2) + "\n").encode()


def materials(seed, body):
    if k.digest(body) != BODY_SHA256:
        raise ValueError("unexpected rendered baseline")
    bodies = {"none": b"", "short": k.SHORT.encode(), "current": body,
              "current_plus": body + b"\n" + ADDITION.encode() + b"\n"}
    plan = list(schedule(seed))
    if len({r["id"] for r in plan}) != 24:
        raise ValueError("expected 24 unique packets")
    files = {"plan.json": encoded(plan)}
    for row in plan:
        prefix = row["id"] + "/"
        files[prefix + "repo/go.mod"] = k.study.MODULE
        files[prefix + "repo/logic.go"] = k.source(row)
        files[prefix + "brief.md"] = k.BRIEF.format(
            scope=k.SCOPES["test"], contract=k.TASKS[row["task"]].contract).encode()
        files[prefix + "guidance.md"] = bodies[row["guidance"]]
    files["registration.json"] = encoded({
        "study": "reduced-go-v1", "stage": "preparation-only", "seed": seed,
        "plan_sha256": k.digest(files["plan.json"]),
        "protocol_sha256": {p: k.digest((HERE / p).read_bytes()) for p in PROTOCOL},
        "source_sha256": SOURCE_SHA256, "addition_sha256": k.digest(ADDITION.encode()),
        "guidance_sha256": {arm: k.digest(v) for arm, v in bodies.items()},
        "sessions": len(plan), "max_attempts": sum(r["attempts"] for r in plan),
        "max_public_checks": sum(r["checks"] for r in plan),
    })
    files["SHA256SUMS"] = "".join(
        f"{k.digest(v)}  {p}\n" for p, v in sorted(files.items())).encode()
    return files


def prepare(root, skill=CURRENT):
    if k.digest(skill.read_bytes()) != SOURCE_SHA256:
        raise ValueError("use --current with the frozen baseline specified in REDUCED.md")
    files = materials(secrets.token_hex(32), k.current(skill).encode())
    root.mkdir(mode=0o700, parents=True)
    for name, data in files.items():
        path = root / name
        path.parent.mkdir(parents=True, exist_ok=True)
        with path.open("xb") as out:
            out.write(data)
    return k.digest(files["SHA256SUMS"])


def verify(root):
    if root.is_symlink() or not root.is_dir():
        raise ValueError("expected a private packet directory")
    paths = set()
    for path in root.rglob("*"):
        if path.is_symlink() or not (path.is_dir() or path.is_file() and path.stat().st_nlink == 1):
            raise ValueError("unexpected link or special file")
        paths.add(path.relative_to(root).as_posix())
    registration = json.loads((root / "registration.json").read_bytes())
    seed = registration.get("seed") if isinstance(registration, dict) else None
    baseline = next(r["id"] for r in schedule(seed) if r["guidance"] == "current")
    files = materials(seed, (root / baseline / "guidance.md").read_bytes())
    expected = set(files) | {p.as_posix() for f in files for p in Path(f).parents if p != Path(".")}
    if paths != expected:
        raise ValueError("missing or extra inputs")
    for name, data in files.items():
        if (root / name).read_bytes() != data:
            raise ValueError(f"changed input: {name}")
    return k.digest(files["SHA256SUMS"])


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="mode", required=True)
    p = sub.add_parser("prepare")
    p.add_argument("root", type=Path)
    p.add_argument("--current", type=Path, default=CURRENT)
    sub.add_parser("verify").add_argument("root", type=Path)
    args = parser.parse_args()
    try:
        digest = prepare(args.root, args.current) if args.mode == "prepare" else verify(args.root)
    except (OSError, ValueError) as exc:
        parser.error(str(exc))
    print(json.dumps({"mode": args.mode, "manifest_sha256": digest}))


if __name__ == "__main__":
    main()
