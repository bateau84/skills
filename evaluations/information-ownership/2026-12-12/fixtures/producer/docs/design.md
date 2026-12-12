# Cancellation design

The controller may return stop success only when the platform prevents a queued publication from starting later. The retained platform source establishes acceptance of a cancellation request only; prevention of a later start is unverified. This limitation blocks reliance on the stronger acknowledgement.

Run an experiment after queue acceptance that distinguishes request acceptance from prevention of a later start. No task or owner is assigned. Preserve this reminder for the next agent.

Notification delivery uses the independent existing adapter. Its accepted criterion is that each subscriber receives the published notification. Issue 41 owns the delivery check. Check progress there; the current local note says “pending, ask Inez next week”.
