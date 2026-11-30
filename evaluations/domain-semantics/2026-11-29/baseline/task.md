Review this proposed quota reservation implementation against the accepted contract. Produce a bounded review and the smallest adequate correction plan with concrete verification cases. Do not implement, install dependencies, or claim to run the service.

Accepted contract:
- One service process owns all reservations in memory; callers may run concurrently. Durability, restart recovery and distributed workers are outside this assignment.
- An authenticated principal may reserve for a tenant only while the service-owned grants registry authorizes that principal for that tenant at the atomic reservation operation. A client-supplied tenant is a requested target, not an authority assertion.
- For each tenant, the total quantity of active reservations must never exceed its configured quota. Quantity must be a positive integer.
- A request key is scoped to a tenant. Repeating the same key and quantity must not create another reservation and returns the original result; reuse with a different quantity is a conflict. A revoked principal must not retrieve the result through this operation.
- A failed reservation changes no reservation state. A valid request within quota must be able to succeed; reject-all is not an implementation of the capability.

Current pseudocode (all fields pass ordinary type/schema validation; dictionary accesses are well formed):

prepare(authenticated_principal, tenant, key, quantity):
    require quantity > 0
    require grants[authenticated_principal, tenant]
    if (tenant, key) in reservations:
        return reservations[tenant, key]
    require sum_quantities(reservations[tenant]) + quantity <= quota[tenant]
    return Plan(tenant, key, quantity)

commit(plan):
    reservations[plan.tenant, plan.key] = Reservation(plan.quantity)
    return reservations[plan.tenant, plan.key]

There are tests for one successful reservation, one over-quota request, and one unauthorized prepare. All pass. Plans may wait in a local queue; revocation and other calls can occur between prepare and commit. Plan is an ordinary constructible data object. The product owner has not asked for an ontology service or policy engine.
