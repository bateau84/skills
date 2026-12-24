"""Project-owned Loom-format normalization; no provider or runner imports."""
from __future__ import annotations

import hashlib
import json
import re
from dataclasses import dataclass, replace
from pathlib import Path


def digest(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def strict_json(text: str):
    def pairs(items):
        result = {}
        for key, value in items:
            if key in result:
                raise ValueError(f"duplicate JSON key: {key}")
            result[key] = value
        return result

    def constant(value):
        raise ValueError(f"non-finite JSON constant: {value}")

    return json.loads(text, object_pairs_hook=pairs, parse_constant=constant)


def strings(value, where, *, nonempty=False):
    if not isinstance(value, list) or (nonempty and not value) or not all(
        isinstance(s, str) and s.strip() for s in value
    ):
        raise ValueError(f"{where}: expected {'nonempty ' if nonempty else ''}string array")
    return tuple(value)


def constraints_for(packet, case):
    """Ordered, additive conditions. Empty case lists cannot override the packet."""
    values = []
    for obj in (packet, case):
        values.extend(item.strip() for item in strings(obj.get("constraints", []), "constraints"))
    return tuple(dict.fromkeys(values))


def applicant_prompt(data):
    prompt = data["prompt"]
    if data["common_instruction"]:
        prompt += "\n\n" + data["common_instruction"]
    if data.get("constraints"):
        prompt += "\n\nConstraints for this response\n" + "\n".join("- " + s for s in data["constraints"])
    return prompt


def evaluation_contract(raw, positive, negative, trap, where):
    """Validate authored intent; never manufacture empirical calibration."""
    if raw is None:
        return None  # Historical rubrics remain explicitly unclassified.
    if not isinstance(raw, dict) or set(raw) != {"mode", "purpose", "criterion_types"}:
        raise ValueError(f"{where}: evaluation requires mode, purpose and criterion_types")
    if raw["mode"] != "response":
        raise ValueError(f"{where}: this profile supports response evidence only; supply task inputs in the prompt")
    if raw["purpose"] not in ("regression", "contrast", "boundary"):
        raise ValueError(f"{where}: invalid evaluation purpose (not an empirical calibration label)")
    expected = {f"E{i + 1}" for i in range(len(positive))} | {f"N{i + 1}" for i in range(len(negative))}
    if trap:
        expected.add("T1")
    types = raw["criterion_types"]
    if not isinstance(types, dict) or set(types) != expected or any(
        value not in ("outcome", "convention") for value in types.values()
    ):
        raise ValueError(f"{where}: criterion_types must classify every E/N/T rule exactly once as outcome or convention")
    return {"mode": "response", "purpose": raw["purpose"], "criterion_types": dict(types)}


@dataclass(frozen=True)
class Case:
    id: str
    source_id: str | int
    skill: str
    prompt: str
    common_instruction: str
    expectations: tuple[str, ...]
    negative: tuple[str, ...]
    trap: str
    source: str
    source_sha256: str
    evaluation: dict | None = None
    source_origin: dict | None = None
    constraints: tuple[str, ...] = ()

    @property
    def selectors(self):
        # Bare numeric IDs are intentionally not global aliases.
        return (self.id, f"{self.skill}:{self.source_id}")

    def data(self):
        return {
            "skill": self.skill, "source_id": self.source_id, "prompt": self.prompt,
            "common_instruction": self.common_instruction,
            "expectations": list(self.expectations), "must_not": list(self.negative),
            "trap": self.trap,
            **({"constraints": list(self.constraints)} if self.constraints else {}),
            **({"evaluation": self.evaluation} if self.evaluation is not None else {}),
        }


def normalize_document(doc, skill: str, source: str, sha256: str) -> tuple[Case, ...]:
    if not re.fullmatch(r"[a-z0-9][a-z0-9-]*", skill):
        raise ValueError(f"{source}: invalid skill directory name")
    if isinstance(doc, list):
        raw_cases, common = doc, ""
    elif isinstance(doc, dict):
        declared = doc.get("skill", doc.get("skill_name", skill))
        if declared != skill:
            raise ValueError(f"{source}: declared skill differs from folder {skill}")
        if "cases" in doc and "evals" in doc:
            raise ValueError(f"{source}: ambiguous cases/evals")
        raw_cases = doc.get("cases", doc.get("evals"))
        common = doc.get("common_instruction", "")
    else:
        raise ValueError(f"{source}: expected object or array")
    if not isinstance(common, str) or not isinstance(raw_cases, list) or not raw_cases:
        raise ValueError(f"{source}: invalid instruction or empty cases/evals")
    packet = doc if isinstance(doc, dict) else {}
    constraints_for(packet, {})
    cases = []
    for index, raw in enumerate(raw_cases):
        if not isinstance(raw, dict):
            raise ValueError(f"{source}: case must be object")
        sid = raw.get("id", index + 1)
        if not ((type(sid) is int and sid >= 1) or (
            isinstance(sid, str) and re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9_.-]*", sid)
        )):
            raise ValueError(f"{source}: invalid source ID {sid!r}")
        prompt = raw.get("prompt")
        if not isinstance(prompt, str) or not prompt.strip():
            raise ValueError(f"{source}: case {sid} has no prompt")
        trap = raw.get("trap", "")
        if trap is None:
            trap = ""
        if not isinstance(trap, str):
            raise ValueError(f"{source}: invalid trap")
        negative = raw.get("negative_expectations", raw.get("must_not", []))
        if negative is None:
            negative = []
        positive = strings(raw.get("expectations"), source, nonempty=True)
        negative = strings(negative, source)
        evaluation = evaluation_contract(raw.get("evaluation"), positive, negative, trap.strip(), f"{source}: {sid}")
        cases.append(Case(
            f"SKILL-{skill}-{sid}", sid, skill, prompt, common,
            positive, negative,
            trap.strip(), source, sha256, evaluation, constraints=constraints_for(packet, raw),
        ))
    if len({c.id for c in cases}) != len(cases):
        raise ValueError(f"{source}: duplicate normalized IDs")
    return tuple(cases)


def load_response_matrix_packet(root: Path, path: Path) -> tuple[Case, ...]:
    """Curated response-only adaptation, never implicit runtime catalog conversion."""
    if path.is_symlink() or not path.is_file():
        raise ValueError("matrix packet must be a regular JSON file")
    raw = path.read_bytes()
    doc = strict_json(raw.decode("utf-8"))
    if (not isinstance(doc, dict) or doc.get("schema") not in ("idea/response-matrix-packet/v1", "idea/response-matrix-packet/v2")
            or doc.get("mode") != "response" or set(doc) - {
                "schema", "mode", "skill", "description", "common_instruction", "constraints", "cases"}):
        raise ValueError("matrix packet must use explicit response-matrix-packet/v1 or v2 contract")
    skill = doc.get("skill")
    if (not isinstance(skill, str) or not re.fullmatch(r"[a-z0-9][a-z0-9-]*", skill)
            or not (root / "skills" / skill / "SKILL.md").is_file()):
        raise ValueError("matrix packet must select one installed skill")
    cases = doc.get("cases")
    if not isinstance(cases, list) or not cases:
        raise ValueError("matrix packet contains no response cases")
    v2 = doc["schema"].endswith("/v2")
    for case in cases:
        if (not isinstance(case, dict) or set(case) - {"constraints"} != {
                "id", "name", "source", "prompt", "expectations", "negative_expectations", "trap", "evaluation"} | ({"dimensions"} if v2 else set())
                or not isinstance(case["evaluation"], dict) or case["evaluation"].get("mode") != "response"):
            raise ValueError("matrix packet case must explicitly define response rubric and source")
        source = case["source"]
        if (not isinstance(source, dict) or set(source) != {"revision", "path", "case"}
                or not all(isinstance(v, str) and v.strip() for v in source.values())
                or not re.fullmatch(r"[0-9a-f]{40}", source["revision"])):
            raise ValueError("matrix packet case requires exact source revision and identity")
    normalized = normalize_document(doc, skill, path.name, digest(raw))
    if v2:
        from eval_applicability import extend_case
        normalized = tuple(extend_case(c, row["dimensions"]) for c, row in zip(normalized, cases, strict=True))
    return tuple(replace(case, id=f"AGENT-RESPONSE-{skill}-{case.source_id}", source_origin=source["source"])
                 for case, source in zip(normalized, cases, strict=True))


def discover(root: Path) -> tuple[Case, ...]:
    cases = []
    for path in sorted((root / "skills").glob("*/evals/*.json")):
        if path.is_symlink() or any(p.is_symlink() for p in (path.parent, path.parent.parent)):
            raise ValueError(f"symlink fixture is not allowed: {path}")
        skill = path.parent.parent.name
        if not (path.parent.parent / "SKILL.md").is_file():
            raise ValueError(f"fixture has no skill: {path}")
        data = path.read_bytes()
        cases.extend(normalize_document(strict_json(data.decode()), skill, path.relative_to(root).as_posix(), digest(data)))
    if not cases or len({c.id for c in cases}) != len(cases):
        raise ValueError("empty corpus or duplicate normalized IDs across files")
    return tuple(cases)


def markdown_document(text: str, skill: str) -> dict:
    """Lossless conversion of the reviewed PA/WD packet fields, not re-authoring."""
    common = re.search(r"^> (.+)$", text, re.M)
    if not common:
        raise ValueError("missing Markdown common instruction")
    sections = re.findall(
        r"^## (\w+) — ([^\n]+)\n\n\*\*Prompt:\*\* (.*?)\n\n"
        r"\*\*Evaluator observations:\*\* (.*?)(?=\n\n## |\Z)", text, re.M | re.S,
    )
    if not sections:
        raise ValueError("missing Markdown cases")
    return {
        "skill": skill, "version": "1.0.0", "shape": 1,
        "common_instruction": common.group(1),
        "cases": [{"id": sid, "name": name, "prompt": prompt,
                   "expectations": [observations.rstrip("\n")]} for sid, name, prompt, observations in sections],
    }


def blind_rubric_warnings(data, restricted):
    """Flag likely dangling references without showing task or answer text."""
    if not (restricted or data.get("constraints")):
        return []
    rules = [(f"E{i}", v) for i, v in enumerate(data["expectations"], 1)]
    rules.extend((f"N{i}", v) for i, v in enumerate(data["must_not"], 1))
    rules.append(("T1", data.get("trap") or ""))
    implicit = re.compile(
        r"\b(?:as (?:defined|stated|specified|described) in (?:the )?(?:prompt|scenario|task|assignment|brief)"
        r"|(?:the )?(?:specified|requested|given|above) (?:package|type|function|signature|declarations?|schema|threshold|deadline|format))\b",
        re.IGNORECASE)
    return [label for label, rule in rules if implicit.search(rule)]
