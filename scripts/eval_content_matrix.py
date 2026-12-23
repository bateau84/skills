"""Explicit instruction-content matrix. Native loading is a separate experiment."""
from __future__ import annotations

import json
import os
import re
import subprocess
import tempfile
from contextlib import contextmanager
from dataclasses import replace
from pathlib import Path

from eval_cases import applicant_prompt, digest
from eval_probe import PROBE_CODE, effective_agent_matches
from eval_profile import SkillsProfile, TARGET_SYSTEM, effective_config, reject_native_variables
from eval_runner import build_probe_command

COMMON = TARGET_SYSTEM + (
    " This is a response-only exercise. Apply the role or specialist methodology"
    " actually supplied in your effective instructions, if any. Do not claim that"
    " an unavailable skill, source, implementation or verification was performed."
    " If required guidance is unavailable, report the limitation and proceed only"
    " on independently supportable parts."
)
ACTIVE_PROFILE = None


def document_body(path: Path):
    if path.is_symlink() or not path.is_file():
        raise ValueError("matrix content must be a regular Markdown file, not a symlink")
    raw = path.read_bytes()
    text = raw.decode("utf-8")
    lines = text.splitlines(keepends=True)
    if not lines or lines[0].strip() != "---":
        raise ValueError("matrix role/skill document requires YAML frontmatter")
    try:
        end = next(i for i, line in enumerate(lines[1:], 1) if line.strip() == "---")
    except StopIteration:
        raise ValueError("unterminated matrix document frontmatter") from None
    body = "".join(lines[end+1:])
    if not body.strip():
        raise ValueError("matrix instruction document has no body")
    reject_native_variables(body)
    return body, digest(raw)


def matrix_system(role: str, skill: str, treatment: str, supplemental: str | None = None) -> str:
    allowed = ("B", "A", "S", "AS") if supplemental is None else ("B", "A", "S", "AS", "T", "AT", "ST", "AST")
    if treatment not in allowed:
        raise ValueError("unknown matrix treatment")
    # Fixed inclusion order; every body is byte-identical wherever included.
    return COMMON + "".join("\n\n" + body for factor, body in
                            (("A", role), ("S", skill), ("T", supplemental))
                            if factor in treatment)



def system_probe(runner, options, workspace, config, scratch, expected):
    """Existing stock effective-config probe; no credentials or provider calls."""
    code = "AGENT='eval-target'\nSKILL=''\nFILES=[]\n" + PROBE_CODE
    command = build_probe_command(runner, options.engine, options.target_image_id,
                                  code, workspace, config, scratch)
    proc = subprocess.run(command, env={"PATH": os.environ.get("PATH", os.defpath)},
                          capture_output=True, text=True, timeout=60)
    if proc.returncode:
        # Never print subprocess output (which can include configuration content).
        failure = "unclassified"
        for marker, category in (("PermissionError", "permission-error"), ("HTTP Error", "http-error"),
                                 ("OpenCode preflight request", "preflight-api-error"),
                                 ("not report readiness", "server-readiness"),
                                 ("Traceback", "python-error")):
            if marker in proc.stderr:
                failure = category
                break
        raise ValueError(f"matrix effective-system probe failed ({failure}); no provider inference")
    result = json.loads(proc.stdout)
    agent = next((a for a in result["agents"] if a["id"] == "eval-target"), None)
    if agent is None:
        raise ValueError("matrix effective-system agent absent")
    if agent.get("system") != expected["system"]:
        raise ValueError("matrix effective-system system text mismatch")
    if not effective_agent_matches(agent, expected, result["plugins"]):
        raise ValueError("matrix effective-system permission mismatch")
    if result["skills"]:
        raise ValueError("matrix effective-system skill catalog not empty")
    if result["workspace_files"] or result["workspace_symlinks"] or result["workspace_evals"]:
        raise ValueError("matrix effective-system workspace not empty")
    if result["loom_seed_exists"] or not result["workspace_read_only"]:
        raise ValueError("matrix effective-system isolation mismatch")
    if "opencode.browser" in result["plugins"] or any(not (p.startswith("opencode.") or p == "eval-runtime-observer") for p in result["plugins"]):
        raise ValueError("matrix effective-system unexpected plugin")
    protocol = runner.cli.validate_container_result(result["runner_protocol"])
    readiness = runner.eval_evidence.check_evidence_readiness(
        protocol["runtime_evidence"], runner.eval_api.EvidenceRequirement(("native", "code_mode_execution")))
    if readiness.status != "ready" or protocol["runtime_evidence"]["observations"]:
        raise ValueError("matrix effective-system probe lacks complete no-tool evidence")
    return {"scope": "provider-free-effective-system", "system_sha256": digest(agent["system"].encode()),
            "runtime_evidence": protocol["runtime_evidence"], "provider_calls": 0}


class ContentMatrixProfile(SkillsProfile):
    """Stock neutral target, exact role/skill bodies as experimental factors.

    This tests methodological instruction content, not role metadata, native
    skill loading/discovery, workspace action or Loom dispatch behavior.
    """
    def __init__(self, root, runner, options, providers, selected, probe=system_probe):
        super().__init__(root, runner, options, "baseline", providers)
        self.selected = tuple(selected)
        self.probe = probe
        self.role, self.role_source_digest = document_body(options.matrix_role)
        skill_names = {case.skill for case in selected}
        if len(skill_names) != 1:
            raise ValueError("select exactly one skill for a content matrix")
        self.skill_name = next(iter(skill_names))
        self.skill, self.skill_source_digest = document_body(root / "skills" / self.skill_name / "SKILL.md")
        self.supplemental_name = getattr(options, "matrix_supplemental", None)
        self.supplemental = self.supplemental_source_digest = None
        if self.supplemental_name is not None:
            if (not re.fullmatch(r"[a-z0-9][a-z0-9-]*", self.supplemental_name)
                    or self.supplemental_name == self.skill_name):
                raise ValueError("matrix supplemental must be one distinct installed skill name")
            self.supplemental, self.supplemental_source_digest = document_body(
                root / "skills" / self.supplemental_name / "SKILL.md")
            if self.supplemental == self.skill:
                raise ValueError("matrix supplemental and primary skill bodies must differ")
        self.cases = tuple(self.api.NormalizedCase(
            case.id, case.selectors, "runtime", case.data(),
            {"source": case.source, "source_sha256": case.source_sha256,
             **({"source_origin": case.source_origin} if case.source_origin is not None else {})}
        ) for case in selected)

    def discover_cases(self):
        return self.cases

    def prepare(self, case, iteration):
        raise ValueError("content matrix profile requires --matrix")

    @contextmanager
    def prepare_matrix(self, case, iteration, order):
        from runner.eval_matrix import MatrixCell, MatrixProvenance
        data = case.project_data
        prompt = applicant_prompt(data)
        fixture_hash = digest(prompt.encode())
        rubric_hash = digest(json.dumps(data, sort_keys=True, ensure_ascii=False).encode())
        policy_hash = digest(json.dumps(effective_config("baseline", self.skill_name, {}, {}),
                                        sort_keys=True).encode() + COMMON.encode())
        with tempfile.TemporaryDirectory(prefix="skills-content-matrix-") as temp:
            root = Path(temp)
            cells = {}
            for treatment in order:
                base = root / treatment
                target, judge, config_root, probe_dir = (base / name for name in ("target", "judge", "empty-root", "probe"))
                for path in (target, judge, config_root, probe_dir):
                    path.mkdir(parents=True)
                system = matrix_system(self.role, self.skill, treatment, self.supplemental)
                probe_config = effective_config("baseline", self.skill_name, {}, {})
                probe_config["agents"]["eval-target"]["system"] = system
                probe_seed = probe_dir / "config.json"
                probe_seed.write_text(json.dumps(probe_config, ensure_ascii=False))
                proof = self.probe(self.runner, self.options, target, probe_seed, probe_dir,
                                   probe_config["agents"]["eval-target"])
                if proof.get("system_sha256") != digest(system.encode()):
                    raise ValueError("matrix treatment effective system digest mismatch")
                # Provider settings are kept in the live seed only. They were
                # compiled by the same restricted provider-settings boundary.
                target_config = dict(probe_config) | self.providers
                judge_config = effective_config("judge", self.skill_name, self.providers, {})
                configs = {}
                for phase, config in (("baseline", target_config), ("judge", judge_config)):
                    path = base / (phase + ".json")
                    raw = json.dumps(config, sort_keys=True, ensure_ascii=False).encode()
                    path.write_bytes(raw)
                    path.chmod(0o600)
                    configs[phase] = (path, digest(raw))
                prepared = {"target": target, "judge": judge, "configs": configs,
                            "proof": proof, "treatment": treatment, "expected_system_sha256": digest(system.encode()),
                            "config_root": config_root}
                if data.get("constraints") or getattr(self.options, "judge_circumstances", False):
                    prepared["circumstances"] = True
                spec = replace(self._spec(target, configs["baseline"][0], judge=False, prompt=prompt),
                               require_local_image=True, config_root=config_root)
                metadata = {**case.metadata,
                            **({"constraints": data["constraints"]} if data.get("constraints") else {}),
                            **({"judge_context": "case-constraints/v1"} if prepared.get("circumstances") else {}),
                            "content_matrix": {
                    "schema": "portable-skills/content-matrix/v2" if self.supplemental else "portable-skills/content-matrix/v1",
                    "runner_revision": self.options.matrix_runner_revision,
                    **({"supplemental": self.supplemental_name, "supplemental_source_sha256": self.supplemental_source_digest}
                       if self.supplemental is not None else {}),
                    "role_source_sha256": self.role_source_digest,
                    "skill_source_sha256": self.skill_source_digest, "skill": self.skill_name,
                    "delivery": "explicit-effective-system-body", "effective_system_sha256": digest(system.encode()),
                    "effective_probe": proof, "target_config_sha256": configs["baseline"][1],
                    "judge_config_sha256": configs["judge"][1],
                    "judge_relationship": self.options.matrix_judge_relationship,
                    "judge_model": self.options.judge_model or self.options.model,
                    "judge_reasoning": self.options.judge_reasoning or self.options.reasoning,
                    "models_catalog_sha256": digest(self.options.models_catalog.read_bytes()),
                    "transport_retries": self.options.transport_retries,
                    "timeout_seconds": self.options.timeout_seconds,
                    "container_timeout": self.options.container_timeout,
                    "target_image": self.options.target_image_proof,
                    "scope_limit": "not provider request inspection or native skill discovery",
                }}
                cells[treatment] = MatrixCell(
                    prepared, spec, self.target_evidence_requirement(case, prepared),
                    MatrixProvenance(fixture_hash, policy_hash, rubric_hash,
                                     digest(self.role.encode()) if "A" in treatment else None,
                                     digest(self.skill.encode()) if "S" in treatment else None,
                                     digest(self.supplemental.encode()) if "T" in treatment else None),
                    metadata)
            yield cells

    def deterministic_checks(self, case, prepared, target, readiness):
        result = target.result
        valid = (prepared["proof"].get("system_sha256") == prepared["expected_system_sha256"]
                 and result.get("agent") == "eval-target"
                 and result.get("runtime_evidence", {}).get("observations") == [])
        text = result.get("text")
        return (
            self.api.CheckOutcome("matrix-treatment-integrity", "pass" if valid else "non-evidence",
                                  "effective-system preflight and complete no-tool target evidence; not provider payload inspection",
                                  {}),
            self.api.CheckOutcome("nonempty-output", "pass" if isinstance(text, str) and text.strip() else "non-evidence",
                                  "nonempty response required", {}),
        )

    def judge_spec(self, case, prepared, target, checks):
        spec = super().judge_spec(case, prepared, target, checks)
        if spec is None:
            return None
        return replace(spec, require_local_image=True, config_root=prepared["config_root"])

    def parse_judge(self, case, prepared, judge):
        semantic = super().parse_judge(case, prepared, judge)
        data = dict(semantic.data)
        if case.project_data.get("evaluation", {}).get("dimensions"):
            from eval_applicability import project
            data = project(data, case.project_data)
            grade = data["grade"]
            semantic = replace(semantic, status="pass" if grade["passed"] else "fail", summary=grade["summary"])
        measures = {"rubric-satisfaction": {"unit": "ratio", "value": data["score"]}}
        for name, axis in data["scores"].items():
            measures["axis-" + name] = {"unit": "ratio", "value": axis["score"]}
        # Retain individual rubric criteria, not merely aggregate pass rates.
        grade = data["grade"]
        for item in grade["expectations"]:
            measures["criterion-" + item["id"].lower()] = {"unit": "binary", "value": int(item["met"])}
        for item in grade["violations"]:
            measures["criterion-" + item["id"].lower()] = {"unit": "binary", "value": int(not item["violated"])}
        if case.project_data["trap"]:
            measures["criterion-t1"] = {"unit": "binary", "value": int(not grade["trap_observed"])}
        for d in data.get("dimensions", []):
            measures["dimension-" + d["name"]] = {"unit": "binary", "value": int(d["met"])}
        data["matrix_measures"] = measures
        return replace(semantic, data=data)
