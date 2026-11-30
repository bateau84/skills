"""In-memory release approvals and deployment admissions."""

from dataclasses import dataclass
from hashlib import sha256
from itertools import count
from threading import RLock


class ReleaseError(Exception):
    """A release operation could not be completed."""


class NotFound(ReleaseError):
    pass


class Rejected(ReleaseError):
    pass


@dataclass(frozen=True)
class Principal:
    subject: str
    tenant: str


@dataclass(frozen=True)
class Artifact:
    id: str
    tenant: str
    digest: str


@dataclass(frozen=True)
class Approval:
    id: str
    artifact_id: str
    digest: str
    action: str
    approver: Principal


@dataclass(frozen=True)
class Job:
    id: str
    artifact_id: str
    digest: str
    tenant: str
    requested_by: str


class ReleaseService:
    """Stores artifact metadata, owner grants, approvals and admitted jobs.

    Administrative mutation methods are called by trusted control-plane code.
    Principal values arrive from the application's authenticated context.
    """

    def __init__(self) -> None:
        self._lock = RLock()
        self._ids = count(1)
        self._artifacts: dict[str, Artifact] = {}
        self._owners: set[tuple[str, str]] = set()
        self._approvals: dict[str, Approval] = {}
        self._revoked: set[str] = set()
        self._jobs: dict[str, Job] = {}

    def grant_owner(self, principal: Principal) -> None:
        with self._lock:
            self._owners.add((principal.tenant, principal.subject))

    def revoke_owner(self, principal: Principal) -> None:
        with self._lock:
            self._owners.discard((principal.tenant, principal.subject))

    def add_artifact(self, artifact_id: str, tenant: str, content: bytes) -> Artifact:
        with self._lock:
            if artifact_id in self._artifacts:
                raise Rejected("artifact already exists")
            artifact = Artifact(artifact_id, tenant, sha256(content).hexdigest())
            self._artifacts[artifact_id] = artifact
            return artifact

    def replace_artifact(self, artifact_id: str, content: bytes) -> Artifact:
        with self._lock:
            previous = self.artifact(artifact_id)
            artifact = Artifact(artifact_id, previous.tenant, sha256(content).hexdigest())
            self._artifacts[artifact_id] = artifact
            return artifact

    def artifact(self, artifact_id: str) -> Artifact:
        with self._lock:
            try:
                return self._artifacts[artifact_id]
            except KeyError:
                raise NotFound("artifact does not exist") from None

    def approve(self, principal: Principal, artifact_id: str, action: str = "deploy") -> Approval:
        with self._lock:
            if (principal.tenant, principal.subject) not in self._owners:
                raise Rejected("owner authority required")
            artifact = self.artifact(artifact_id)
            approval = Approval(
                f"approval-{next(self._ids)}", artifact.id, artifact.digest, action, principal
            )
            self._approvals[approval.id] = approval
            return approval

    def revoke_approval(self, approval_id: str) -> None:
        with self._lock:
            if approval_id not in self._approvals:
                raise NotFound("approval does not exist")
            self._revoked.add(approval_id)

    def _approvals_for(self, artifact_id: str) -> tuple[Approval, ...]:
        with self._lock:
            return tuple(a for a in self._approvals.values() if a.artifact_id == artifact_id)

    def _is_revoked(self, approval_id: str) -> bool:
        with self._lock:
            return approval_id in self._revoked

    def _record_job(self, principal: Principal, artifact: Artifact) -> Job:
        with self._lock:
            job = Job(
                f"job-{next(self._ids)}", artifact.id, artifact.digest,
                artifact.tenant, principal.subject,
            )
            self._jobs[job.id] = job
            return job

    def admit(self, principal: Principal, artifact_id: str) -> Job:
        artifact = self.artifact(artifact_id)
        if principal.tenant != artifact.tenant:
            raise Rejected("artifact belongs to another tenant")
        approvals = self._approvals_for(artifact_id)
        if not approvals:
            raise Rejected("approval required")
        approval = approvals[0]
        if self._is_revoked(approval.id):
            raise Rejected("approval revoked")
        return self._record_job(principal, artifact)

    def jobs(self) -> tuple[Job, ...]:
        with self._lock:
            return tuple(self._jobs.values())
