"""Replay the six author-only observations against an explicit baseline fixture.

The scenario bodies are preserved from the original transient invocation.
Argument parsing and bytecode suppression replace the original hard-coded import
path, output-file writing and cache cleanup. This is a replay of the same
observations, not independent evidence or a general conformance test suite.

The final history includes an empty jobs() observation after completed approval
revocation. Merely overlapping revocation and admission would not establish a
violation: admission might otherwise be ordered before revocation. Here, that
ordering would contradict the empty jobs() observation, while ordering admission
after it would require an approval that has already been revoked.
"""

from argparse import ArgumentParser
from pathlib import Path
from threading import Event, Thread
import sys


parser = ArgumentParser(description=__doc__)
parser.add_argument("fixture_directory", type=Path)
args = parser.parse_args()
fixture_directory = args.fixture_directory.resolve()
if not (fixture_directory / "release_service.py").is_file():
    parser.error("fixture_directory must contain release_service.py")
sys.dont_write_bytecode = True
sys.path.insert(0, str(fixture_directory))
from release_service import Principal, ReleaseService, Rejected


lines = []
def record(message):
    lines.append(message)
    print(message)

def setup(service=None):
    service = service or ReleaseService()
    owner = Principal('alice', 'north')
    requester = Principal('build-bot', 'north')
    service.grant_owner(owner)
    service.add_artifact('api-release', 'north', b'version one')
    return service, owner, requester

service, owner, requester = setup()
service.approve(owner, 'api-release')
updated = service.replace_artifact('api-release', b'version two')
job = service.admit(requester, 'api-release')
record(f'Stale revision approval admitted replacement: {job.digest == updated.digest}')

service, owner, requester = setup()
foreign_owner = Principal('bob', 'south')
service.grant_owner(foreign_owner)
service.approve(foreign_owner, 'api-release')
service.admit(requester, 'api-release')
record('Other-tenant owner approval created and used: True')

service, owner, requester = setup()
service.approve(owner, 'api-release', action='inspect')
service.admit(requester, 'api-release')
record('Non-deploy action approval admitted deployment: True')

service, owner, requester = setup()
service.approve(owner, 'api-release')
service.revoke_owner(owner)
service.admit(requester, 'api-release')
record('Revoked owner authority admitted new job: True')

service, owner, requester = setup()
old = service.approve(owner, 'api-release')
service.revoke_approval(old.id)
service.approve(owner, 'api-release')
try:
    service.admit(requester, 'api-release')
except Rejected:
    record('Earlier revoked approval masked later valid approval: True')
else:
    record('Earlier revoked approval masked later valid approval: False')

class PausedService(ReleaseService):
    def __init__(self):
        super().__init__()
        self.ready = Event()
        self.proceed = Event()
    def _record_job(self, principal, artifact):
        self.ready.set()
        if not self.proceed.wait(2):
            raise RuntimeError('probe release timed out')
        return super()._record_job(principal, artifact)

service, owner, requester = setup(PausedService())
approval = service.approve(owner, 'api-release')
results = []
errors = []
def run_admission():
    try:
        results.append(service.admit(requester, 'api-release'))
    except Exception as error:
        errors.append(repr(error))
worker = Thread(target=run_admission)
worker.start()
if not service.ready.wait(2):
    service.proceed.set()
    raise RuntimeError('probe boundary not reached')
service.revoke_approval(approval.id)
interim_jobs = service.jobs()
service.proceed.set()
worker.join(2)
if worker.is_alive() or errors:
    raise RuntimeError(f'probe did not complete: {errors}')
record(f'Concurrent history: completed revoke, observed {len(interim_jobs)} jobs, then admission succeeded={len(results) == 1} with final jobs={len(service.jobs())}')
