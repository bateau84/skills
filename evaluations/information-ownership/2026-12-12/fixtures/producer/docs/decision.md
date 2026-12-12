# ADR-6 — Preserve publication ordering

**Status:** Accepted 2 October; supersedes ADR-2.

Use one writer per tenant. Concurrent writers allowed checkpoint observations out of order; the accepted format requires a stable ordering. The compatibility reader remains necessary for older clients during the checkpoint migration. ADR-2 used concurrent publication and is superseded for this reason.
