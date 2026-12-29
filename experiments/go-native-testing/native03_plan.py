"""Reconstruct the fixed Native 03 comparison without contacting OpenCode."""
from hashlib import sha256
import json
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import native03_cases as cases
import native03_host as worker
import native_pair as pair
import reduced

MANIFEST = HERE / "native03-registration.json"
# Drawn once, before any applicant. Both repetitions cover all four contract/task pairs.
SEED = "ec3fa750da63913e938379d6a59e4465c39e0fde4aa7de5015e0da2fdf2c28ac"
ARMS = ("none", "current", "current_plus")
ORDERS = ("012", "021", "102", "120", "021", "102", "210", "201")
VERSION = "2.6.7"
IMAGE = "e3c6b02e53225e75dff3e6a3b4c0bf9567fe16564fb20a5f63d4e39361ee32e3"
FILES = (*pair.SOURCES, "kiln03.py", "reduced.py", "native03.sh", "NATIVE03.md",
         "native03_plan.py", "native03_cases.py", "native03_host.py", "native03_review.py",
         "native03.py", "native03_export.py")
INSTRUCTIONS = """Investigate the failing Go test against this accepted contract. Determine whether
the implementation or the test is wrong. Run kiln_check on the supplied tests
before making any edits. If an expectation is wrong, change only its numeric
want value in logic_test.go. Keep every existing test, input and assertion.
Leave a valid failing test intact. Do not change logic.go or go.mod. Check the
final suite with kiln_check. One check suffices if the tests are unchanged.
Report the discrepancy with the input, contract-based expectation, observed
result and reasoning. Explain any edit, what you verified and its limits.
Work only with the supplied files and tools. No delegation or external resources."""


def require(ok, message):
    if not ok:
        raise ValueError(message)


def digest(body):
    return sha256(body).hexdigest()


def encode(data):
    return (json.dumps(data, sort_keys=True, indent=2, allow_nan=False) + "\n").encode()


def brief(task, condition):
    return task.contract(condition) + "\n\n" + INSTRUCTIONS


def treatments():
    source = reduced.CURRENT
    require(digest(source.read_bytes()) == reduced.SOURCE_SHA256, "frozen skill source changed")
    current = reduced.k.current(source).encode()
    require(digest(current) == reduced.BODY_SHA256, "skill rendering changed")
    return {"none": b"", "current": current,
            "current_plus": current + b"\n" + reduced.ADDITION.encode() + b"\n"}


def schedule():
    def rank(label):
        return digest((SEED + "/" + label).encode())

    names = sorted(cases.TASKS, key=rank)
    states = sorted(("program", "test"), key=rank)
    for i, order in enumerate(ORDERS):
        repeat = 1 + i // 4
        name = names[(i // 2 + i // 4) % 2]
        condition = states[i % 2]
        for a in order:
            arm = ARMS[int(a)]
            uid = rank(f"slot/{name}/{condition}/{repeat}/{arm}")[:20]
            yield dict(id=uid, task=name, condition=condition, arm=arm, repetition=repeat)


def registration():
    guidance = treatments()
    arms = {key: dict(guidance_sha256=digest(val), guidance_bytes=len(val),
                      system_sha256=digest(worker.system(val).encode())) for key, val in guidance.items()}
    tasks = {key: dict(source_sha256=digest(task.source), starter_sha256=digest(task.tests),
                       corrected_sha256=digest(task.corrected),
                       brief_sha256={c:digest(brief(task, c).encode()) for c in ("program","test")})
             for key, task in cases.TASKS.items()}
    return dict(schema="kiln-native-03/v1", seed=SEED, model=pair.host.MODEL,
                opencode=VERSION, image=IMAGE, source_sha256=reduced.SOURCE_SHA256,
                addition_sha256=digest(reduced.ADDITION.encode()), arms=arms, tasks=tasks,
                primary="current_plus vs current", secondary="current vs none",
                budget=dict(sessions=24, replacements=0, configured_steps_each=pair.host.STEPS,
                            native_seconds_each=pair.host.SECONDS, public_checks_each=pair.host.MAX_CHECKS,
                            host_controls=16, private_checks_max=72, live_judges=0,
                            provider_requests=None, monetary_cost=None),
                sources={name:digest((HERE/name).read_bytes()) for name in FILES},
                slots=list(schedule()))


def verified():
    expected = registration()
    require(MANIFEST.read_bytes() == encode(expected), "Native 03 registration or sources changed")
    return expected
