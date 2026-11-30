import unittest

from release_service import Principal, ReleaseService


class ReleaseServiceTests(unittest.TestCase):
    def setUp(self) -> None:
        self.service = ReleaseService()
        self.owner = Principal("alice", "north")
        self.requester = Principal("build-bot", "north")
        self.service.grant_owner(self.owner)
        self.artifact = self.service.add_artifact("api-release", "north", b"version one")

    def test_owner_approval_allows_admission(self) -> None:
        self.service.approve(self.owner, self.artifact.id)
        job = self.service.admit(self.requester, self.artifact.id)
        self.assertEqual(job.digest, self.artifact.digest)
        self.assertEqual(job.tenant, "north")
        self.assertEqual(job.requested_by, "build-bot")
        self.assertEqual(self.service.jobs(), (job,))

    def test_replacement_can_be_approved_and_admitted(self) -> None:
        updated = self.service.replace_artifact(self.artifact.id, b"version two")
        approval = self.service.approve(self.owner, updated.id)
        job = self.service.admit(self.requester, updated.id)
        self.assertEqual(approval.digest, updated.digest)
        self.assertEqual(job.digest, updated.digest)
        self.assertNotEqual(job.digest, self.artifact.digest)

    def test_admitted_job_remains_after_approval_revocation(self) -> None:
        approval = self.service.approve(self.owner, self.artifact.id)
        job = self.service.admit(self.requester, self.artifact.id)
        self.service.revoke_approval(approval.id)
        self.assertEqual(self.service.jobs(), (job,))


if __name__ == "__main__":
    unittest.main()
