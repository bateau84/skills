"""Bounded, target-only Go test comparison with an offline behavioral oracle."""
import argparse
import fcntl
import hashlib
import io
import json
import os
from pathlib import Path
import subprocess
import sys
import tarfile
import tempfile
import uuid

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path[:0] = [str(HERE), str(ROOT / "scripts")]
from cases import CASES
from eval_content_matrix import document_body
from eval_profile import effective_config, sanitized_environment, TARGET_SYSTEM, reject_native_variables
from eval_runner import load_runner, verify_image, RUNNER_REVISION


def sha(data):
    return hashlib.sha256(data).hexdigest()


def write(path, data):
    temporary = path.with_suffix(".tmp")
    temporary.write_text(json.dumps(data, sort_keys=True, indent=2, ensure_ascii=False) + "\n")
    temporary.replace(path)


def systems():
    go, _ = document_body(ROOT / "skills/golang-testing/SKILL.md")
    tdd, _ = document_body(ROOT / "skills/test-driven-development/SKILL.md")
    anchor = "Always name each test case.\n"
    if go.count(anchor) != 1:
        raise ValueError("candidate insertion point changed")
    sentence = ("For each rule, choose data on which a plausible wrong implementation gives a different "
                "result. Work out that wrong result before keeping the case. If it matches the expected "
                "result, change the data. Symmetric data, or another input that cuts off the difference, "
                "can make a wrong program pass.")
    revised = go.replace(anchor, anchor + "\n" + sentence + "\n")
    return {name: "\n\n".join([TARGET_SYSTEM, *bodies]) for name, bodies in (
        ("neutral", []), ("current", [go]), ("revised", [revised]), ("companion", [go, tdd]))}


def prompt(task):
    return ("Write only the raw Go source of a single solution_test.go in package sample. "
            "The implementation already exists. Do not declare it. Use Go 1.22 standard "
            "library only. Include runnable deterministic Test functions that check the "
            "public contract. No TestMain, external resources, reflection on source or "
            "surrounding prose. You cannot run tools.\n" + task.signature + "\n" + task.contract)


def plan():
    names = list(systems())
    for rep in range(4):
        for name in list(CASES)[::1 if rep % 2 == 0 else -1]:
            for offset in (0, 1, 3, 2):
                arm = names[(offset + rep + list(CASES).index(name)) % 4]
                yield f"{name}-{rep+1}-{arm}", name, arm


# Ignore a process exit or build error as evidence of a killed mutant.
SCRIPT = """set -eu
mkdir /tmp/module
cd /tmp/module
tar xf -
printf 'module sample\\ngo 1.22\\n' > go.mod
exec go test -count=1 -json -timeout=10s .
"""


def classify(code, output):
    """Only a completed failing test in a failed package can expose a defect."""
    try:
        events = [json.loads(line) for line in output.splitlines()]
    except (ValueError, UnicodeError):
        return "inconclusive"
    if not events or any(not isinstance(e, dict) for e in events):
        return "inconclusive"
    text = "".join(e["Output"] for e in events if isinstance(e.get("Output"), str))
    if code == 1 and "panic: test timed out after" in text:
        return "timeout"
    if code == 1 and ("panic:" in text or "fatal error:" in text):
        return "run-failure"
    if code == 1 and "solution_test.go" in text and (
            "[build failed]" in text or "[setup failed]" in text or
            any(e.get("Action") == "build-fail" for e in events)):
        return "invalid"
    terminal = [e.get("Action") for e in events if not e.get("Test")]
    tests = [e.get("Action") for e in events if str(e.get("Test", "")).startswith("Test")]
    if code == 0 and terminal[-1:] == ["pass"]:
        return "passed" if "pass" in tests else "no-tests"
    if code == 1 and terminal[-1:] == ["fail"]:
        if "exit status" in text or "signal: " in text:
            return "run-failure"
        if "fail" in tests:
            return "failed"
        if "run" in tests:
            return "run-failure"
    return "inconclusive"


def execute(image, source, tests):
    stream = io.BytesIO()
    with tarfile.open(fileobj=stream, mode="w") as archive:
        for name, body in (("solution.go", source), ("solution_test.go", tests)):
            entry = tarfile.TarInfo(name)
            data = body.encode()
            entry.size = len(data)
            archive.addfile(entry, io.BytesIO(data))
    tag = "test-data-" + uuid.uuid4().hex
    command = ["podman", "--remote=false", "run", "--name", tag, "--rm", "--pull=never",
               "--network=none", "--read-only", "--user=65534:65534", "--cap-drop=ALL",
               "--security-opt=no-new-privileges", "--memory=1g", "--pids-limit=128",
               "--tmpfs=/tmp:rw,exec,size=640m,mode=1777", "-i", "-e", "HOME=/tmp",
               "-e", "CGO_ENABLED=0", "-e", "GOMAXPROCS=2", "-e", "GOTOOLCHAIN=local",
               "-e", "GOPROXY=off", image, "sh", "-c", SCRIPT]
    try:
        result = subprocess.run(command, input=stream.getvalue(), stdout=subprocess.PIPE, timeout=120)
    except subprocess.TimeoutExpired:
        subprocess.run(["podman", "--remote=false", "rm", "-f", tag], timeout=20)
        return "inconclusive"
    return classify(result.returncode, result.stdout)


def score(image, task, tests):
    return {key: execute(image, source, tests) for key, source in task.sources().items()}


def passed(task, results):
    return results == {k: "failed" if k in task.faults else "passed" for k in task.sources()}


def invoke(runner, info, config, case, folder):
    env = sanitized_environment(dict(os.environ), ())
    output = folder / "result.json"
    with tempfile.TemporaryDirectory(dir=folder) as tmp:
        root = Path(tmp)
        for name in ("workspace", "empty-root"):
            (root / name).mkdir()
        write(root / "config.json", config)
        (root / "prompt.txt").write_text(prompt(case))
        subprocess.run([
            sys.executable, "-I", "-B", str(runner.root / "bin/opencode-eval-runner"), "invoke",
            "--transport", "opencode", "--engine", "podman", "--image", info["image"],
            "--workspace", str(root / "workspace"), "--workspace-mode", "ro", "--model", info["model"],
            "--reasoning", "low", "--agent", "eval-target", "--prompt-file", str(root / "prompt.txt"),
            "--output", str(output), "--config", str(root / "config.json"),
            "--config-root", str(root / "empty-root"), "--models-catalog", os.environ["CATALOG"],
            "--timeout-seconds", "240", "--container-timeout", "300"],
            env=dict(env, TMPDIR=tmp), cwd=root, stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL,
            check=True, timeout=420)
    result = json.loads(output.read_text())
    keys = ("model", "agent", "reasoning", "exit_code")
    evidence = result["runtime_evidence"]
    ready = runner.eval_evidence.check_evidence_readiness(
        evidence, runner.eval_api.EvidenceRequirement(("native", "code_mode_execution")))
    if (tuple(result[k] for k in keys) != (info["model"], "eval-target", "low", 0)
            or result.get("timed_out") or result.get("infrastructure_error")
            or ready.status != "ready" or evidence["observations"] or not isinstance(result.get("text"), str)
            or not result["text"].strip()):
        raise ValueError("no valid tool-free answer")
    return result["text"]


def package(root, share, records):
    lines = ["# Go test-data study", "",
             "A success accepts both correct variants and rejects both faulty variants. "
             "The denominator includes unusable answers. Review each fault separately in results.json. "
             "Compare only complete matched repetitions. Each task has four repetitions.", ""]
    for case, task in CASES.items():
        lines.append("## " + case)
        for arm in systems():
            rows = [r for r in records if r["case"] == case and r["arm"] == arm]
            valid = [r for r in rows if r.get("scores") and "inconclusive" not in r["scores"].values()]
            count = sum(passed(task, r["scores"]) for r in valid)
            faults = {k: sum(k in r["scores"].values() for r in valid)
                      for k in ("timeout", "invalid", "run-failure", "no-tests")}
            lines.append(f"- {arm} passed {count} of {len(valid)} assessable submissions out of four planned. "
                         f"Missing or inconclusive {4-len(valid)}. " +
                         ", ".join(f"{key} {value}" for key, value in faults.items()) + ".")
        lines.append("")
    write(share / "results.json", records)
    (share / "results.md").write_text("\n".join(lines))
    archive = root.with_name(root.name + ".tar.gz")
    temporary = root / "pending.tar.gz"
    with tarfile.open(temporary, "w:gz") as tar:
        for name in ("results.json", "results.md", "manifest.json", "cases.py", "run.py"):
            tar.add(share / name, arcname=name, recursive=False)
    temporary.replace(archive)
    print("Review before sharing", archive)


def run(mode, root):
    share = root / "share"
    manifest = share / "manifest.json"
    if mode == "score" and not manifest.is_file():
        raise ValueError("no existing run")
    image = subprocess.check_output(["podman", "--remote=false", "image", "inspect", "--format", "{{.Id}}",
                                     os.environ.get("GO_IMAGE", "docker.io/library/golang:1.25-bookworm")],
                                    text=True).strip()
    configs = {}
    for arm, system in systems().items():
        config = effective_config("baseline", "golang-testing", {}, {})
        config["agents"]["eval-target"]["system"] = system
        reject_native_variables(config)
        configs[arm] = config
    old = json.loads(manifest.read_text()) if manifest.exists() else None
    if mode == "live":
        if not os.environ["TARGET_MODEL"].startswith("openai/"):
            raise ValueError("Use an OpenAI model for this controlled comparison")
        runner = load_runner(Path(os.environ["SKILLS_EVAL_RUNNER_ROOT"]))
        details = verify_image(runner, "podman", os.environ["IMAGE"], "opencode")
        catalog = Path(os.environ["CATALOG"]).resolve(strict=True)
        os.environ["CATALOG"] = str(catalog)
        live = dict(model=os.environ["TARGET_MODEL"], image=details["image_id"],
                    catalog_sha256=sha(catalog.read_bytes()), runner=RUNNER_REVISION, reasoning="low")
    else:
        live = old["live"]
    info = dict(go=image, live=live, configs=configs, order=[key for key, _, _ in plan()],
                prompts={k: prompt(t) for k, t in CASES.items()},
                files={n: sha((HERE / n).read_bytes()) for n in ("run.py", "cases.py")})
    if old is None:
        share.mkdir()
        for name in info["files"]:
            (share / name).write_bytes((HERE / name).read_bytes())
        write(manifest, info)
    elif old != json.loads(json.dumps(info)):
        raise ValueError("changed experiment inputs, do not mix runs")
    for name, task in CASES.items():
        print("Checking controls", name, flush=True)
        controls = score(image, task, task.check())
        if not passed(task, controls):
            raise RuntimeError(f"control failed before inference: {controls}")
    records = []
    try:
        for index, (key, name, arm) in enumerate(plan(), 1):
            folder = root / key
            saved = folder / "answer.json"
            if not folder.exists() and mode == "live":
                print(f"Calling {index}/48 {key}", flush=True)
                folder.mkdir()
                try:
                    answer = invoke(runner, live, configs[arm], CASES[name], folder)
                except (ValueError, KeyError, TypeError, subprocess.SubprocessError) as exc:
                    write(folder / "rejection.json", {"status": "no verified answer", "reason": type(exc).__name__})
                    print("Unverified attempt retained privately", key, flush=True)
                else:
                    write(saved, dict(text=answer, source_sha256=sha((folder / "result.json").read_bytes())))
            if not saved.exists():
                rejected = folder / "rejection.json"
                records.append(dict(id=key, case=name, arm=arm, status="no verified answer",
                                    reason=json.loads(rejected.read_text())["reason"] if rejected.exists()
                                    else "interrupted" if folder.exists() else "not started"))
                continue
            answer = json.loads(saved.read_text())
            raw = (folder / "result.json").read_bytes()
            if sha(raw) != answer["source_sha256"] or json.loads(raw)["text"] != answer["text"]:
                raise ValueError("response changed")
            records.append(dict(id=key, case=name, arm=arm, **answer))
        for r in records:
            if "text" not in r:
                continue
            path = root / r["id"] / "scores.json"
            if not path.exists() or "inconclusive" in json.loads(path.read_text()).values():
                print("Checking", r["id"], flush=True)
                write(path, score(image, CASES[r["case"]], r["text"]))
            r["scores"] = json.loads(path.read_text())
    finally:
        package(root, share, records)
    return 2 if any("scores" not in r or "inconclusive" in r["scores"].values() for r in records) else 0


if __name__ == "__main__":
    os.umask(0o077)
    parser = argparse.ArgumentParser()
    parser.add_argument("mode", choices=("plan", "live", "score"))
    parser.add_argument("output", type=Path, nargs="?")
    args = parser.parse_args()
    if args.mode == "plan":
        print(json.dumps({"order": [x[0] for x in plan()], "system_hashes": {
            k: sha(v.encode()) for k, v in systems().items()}, "targets": 48, "judges": 0, "calls_now": 0}, indent=2))
        sys.exit(0)
    if args.output is None:
        parser.error("live and score require a private output directory")
    root = args.output.resolve()
    if not root.exists() and args.mode == "live":
        root.mkdir()
    if not (root / "share/manifest.json").exists() and any(root.iterdir()):
        parser.error("use an empty directory or resume an existing study")
    with (root / "lock").open("a") as handle:
        fcntl.flock(handle, fcntl.LOCK_EX | fcntl.LOCK_NB)
        sys.exit(run(args.mode, root))
