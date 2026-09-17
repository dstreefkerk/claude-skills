# GraphQL — Threats and Mitigations

> Sources: OWASP GraphQL Cheat Sheet (`cheatsheetseries.owasp.org/cheatsheets/GraphQL_Cheat_Sheet.html`, continuously updated; retrieved 2026-05-20); GraphQL specification (September 2025 edition is the latest release, superseding October 2021; working draft ongoing at `spec.graphql.org`); Apollo Federation 2.x documentation (`apollographql.com/docs/federation/`); Hasura security best practices (`hasura.io/docs/latest/deployment/security/`); GitHub GraphQL API design notes; Shopify GraphQL design notes; *State of API Security* reports from Wallarm and Salt (most recent editions, 2025-2026); Dolev Farhi *Black Hat GraphQL* (No Starch, 2023).
<!-- Audited 2026-05-20: OWASP GraphQL Cheat Sheet confirmed continuously updated; Apollo Federation 2.x current; annual vendor report years refreshed to 2025-2026. -->
<!-- Audited 2026-09-16: GraphQL specification pinned to the September 2025 release (3 September 2025; prior release October 2021; working draft dated 4 June 2026) per spec.graphql.org, retrieved 2026-09-16. OWASP GraphQL Cheat Sheet, Apollo Federation 2.x, Hasura docs unchanged. -->

GraphQL is a query language where a single endpoint serves all reads and writes, the client constructs the shape of the response, and the server resolves each requested field. The flexibility is the threat model. Where REST exposes a fixed set of endpoints, each with a known cost and a known authorisation surface, GraphQL exposes one endpoint that accepts arbitrary queries — and the cost and authorisation surface depend on the query.

Three patterns dominate GraphQL incidents:

1. **Authorisation gaps at the field-resolver level.** REST authorises per endpoint; GraphQL must authorise per field. A single missed resolver leaks data the rest of the schema is careful with. This is API3:2023 *BOPLA* and API5:2023 *BFLA* applied at finer granularity (see `owasp-api-top10.md`).
2. **Resource exhaustion via query shape.** Depth, complexity, aliasing, and batching let a small request consume a large amount of server work. This is API4:2023 *Unrestricted Resource Consumption*.
3. **Introspection leakage.** GraphQL self-documents via the `__schema` introspection query. Production schemas leak field names, types, deprecated fields, and sometimes the existence of internal fields.

## Table of contents

1. The GraphQL trust model
2. Resource-exhaustion attacks — depth, complexity, alias, batch
3. Introspection and schema leakage
4. Batch queries and N+1 abuse
5. Field-level authorisation
6. Mutations and privilege escalation
7. Persisted queries
8. Federation — Apollo, Hasura
9. Subscriptions and WebSocket-layer threats
10. STRIDE on a GraphQL endpoint
11. Defences and cross-references

---

## 1. The GraphQL trust model

The GraphQL endpoint (typically `POST /graphql`) accepts:

- A query string defining the requested fields.
- Variables.
- An operation name (for multi-operation documents).
- An HTTP `Authorization` header (or cookie) for authentication.

The server resolves each requested field through a *resolver* — code that fetches the value, often by calling a downstream service or database. The trust model has several teeth that REST doesn't:

- The query shape is attacker-controlled within the schema's bounds. The schema is the authorisation contract.
- The set of operations executed per HTTP request is unbounded by default. A single request can execute many resolvers, fan out to many backends, and return a deeply-nested response.
- The cost per request is unpredictable. Two requests of identical size can differ in cost by orders of magnitude.
- Errors are returned per-field, not per-request. A single response can be partial — some fields populated, some `null` with errors. Authorisation failures that return `null` look like missing data.

The threat-modelling implication: a GraphQL endpoint's threat surface is the cross-product of (every field in the schema) × (every authorisation context) × (every query shape that could reach the field). Treat the schema as a configuration artefact that ships with the code and review it as such.

---

## 2. Resource-exhaustion attacks — depth, complexity, alias, batch

### 2.1 Query depth attacks

A nested query traverses related objects: `user → friends → friends → friends → …`. Without depth limits, a moderately-deep query can fan out exponentially. Six levels deep at ten friends each is one million resolvers.

**Mitigation.** Maximum query depth (configurable; common defaults 7-10). Reject queries beyond the limit before execution. Libraries: `graphql-depth-limit` (Node), `graphql-core` query analysis (Python), Apollo built-in depth limiting.

### 2.2 Query complexity / cost analysis

Depth-only limits miss flat-but-expensive queries (`query { allOrders { ... } }` with a million orders). Cost analysis assigns weights to fields and rejects queries whose total cost exceeds a budget per request. Costs can be static (per field type) or dynamic (based on requested `first: N` arguments).

**Mitigation.** Per-field cost weights; per-request budget; per-credential per-window budget. Libraries: `graphql-query-complexity`, Apollo's `@cost` directive, Hasura's `Allow List` plus complexity.

### 2.3 Alias overloading

GraphQL aliases let a client request the same field multiple times under different names:

```graphql
query {
  a1: user(id: 1) { email }
  a2: user(id: 1) { email }
  a3: user(id: 1) { email }
  ...
  a1000: user(id: 1) { email }
}
```

A single HTTP request triggers 1000 resolver invocations. This bypasses naive rate limits ("one request") and per-field-cost limits ("one user field"). It's also the canonical *brute-force* vector — alias overloading on a `verifyOtp(code: $code)` mutation tries 1000 OTPs per request.

**Mitigation.** Alias count limits (configurable; default ≤ 10-20). Reject queries with more aliases than the limit. For sensitive operations (auth, OTP, password reset), disable aliasing entirely (each invocation is a separate HTTP request) or apply per-credential rate limit per *aliased* operation.

### 2.4 Batch query abuse

The GraphQL spec allows multiple operations in a single HTTP request. Some implementations also support an array-of-queries batch format:

```json
[
  { "query": "mutation { verifyOtp(code: \"0000\") }" },
  { "query": "mutation { verifyOtp(code: \"0001\") }" },
  ...
]
```

Same brute-force concern as alias overloading, plus more amplification because each batched operation is its own root.

**Mitigation.** Cap batch size; for sensitive mutations, disable batching; rate-limit at the batched-operation level, not the HTTP level.

### 2.5 Cyclic and recursive types

If the schema defines `User { friends: [User] }`, a query can recurse arbitrarily until depth is hit. Cyclic types are common (organisations, comments, threads). Depth limits handle the worst case. Cycle-aware complexity weights handle the average case.

---

## 3. Introspection and schema leakage

The GraphQL `__schema` and `__type` introspection queries return the full schema — every type, every field, every argument, every deprecated field, every documentation string. GraphQL clients (Apollo Studio, GraphiQL, Insomnia) use introspection for developer ergonomics. Attackers use it to discover the attack surface.

The cheat-sheet language: introspection exposure allows attackers to "learn everything about your API, schemas, mutations, deprecated fields and sometimes unwanted 'private fields'."

### 3.1 Disable introspection in production

Disable introspection in production unless the API is explicitly public. For first-party SPAs, the production client doesn't need introspection at runtime — it was used at build time to generate types.

For partner-facing public APIs (GitHub, Shopify) introspection is intentionally on, but the schema is also fully documented externally. The choice is between "introspection on; treat the schema as public" or "introspection off; the schema is internal".

### 3.2 GraphiQL / Apollo Studio in production

GraphiQL and Apollo Studio Sandbox are interactive IDEs at `/graphql` GET. They're useful in dev; they're an attacker's gift in production. Disable in production builds.

### 3.3 Field suggestion error messages

When a query mentions a field name not in the schema, GraphQL servers often return a helpful error: *"Did you mean `email`?"* This is a fuzzy schema discovery channel. Disable field suggestions in production responses.

### 3.4 Deprecated fields

Deprecated fields still exist and are still resolvable. They often have lower authorisation rigour (the deprecation is *because* the field exposes something it shouldn't). Audit deprecated fields with the same rigour as active ones; sunset them with a hard removal, not just a deprecation marker.

---

## 4. Batch queries and N+1 abuse

GraphQL resolvers naively trigger N+1 database queries: one query to get N users, then N queries to get each user's friends. Performance is addressed via dataloader / batching libraries. Security is *not* addressed by the same libraries.

Threats:

- **N+1 amplification.** A query that retrieves 100 users with their friends triggers 101 DB queries. Multiply across alias overloading: 1000 aliased users × N+1 = 101 000 queries.
- **Inefficient resolver authorisation.** If each resolver invocation calls the authorisation system, batched queries amplify auth-system load. If authorisation is checked once per batch, the batched authorisation may be wrong-grained.

**Mitigations.** Dataloader for performance; per-field cost weights for security; per-credential rate limit at the resolver level for high-cost fields.

---

## 5. Field-level authorisation

REST authorisation is typically per endpoint: this handler checks the caller can access this resource. GraphQL has no endpoints in that sense. Authorisation must be per field, in each resolver — or at a centralised authorisation directive layer.

### 5.1 The recurring failure pattern

A GraphQL service authorises *at the entry point* — "is this caller authenticated as a dealership user?" — and trusts the rest of the schema once the gate is passed. The Peloton 2021 pattern (REST) and Twitter 2022 pattern (REST) both have GraphQL analogues. See `api-case-studies.md`.

In GraphQL, the authorisation gap usually means:

- A nested field that reaches into another tenant's data.
- A mutation that operates on an object the caller doesn't own.
- A field that returns more properties than the caller is entitled to (API3:2023 BOPLA — field-level visibility).
- A union type whose authorisation depends on the runtime type, but the type-discriminator path is itself unauthenticated.

### 5.2 Where to put the check

Three patterns:

- **Resolver-level checks.** Each resolver does its own authorisation. Most flexible; easy to miss a resolver. Pair with a CI check that every resolver imports an `authorize()` helper.
- **Directive-based authorisation.** Schema-level `@auth(requires: ROLE)` directive intercepted by middleware. Authorisation is declarative in the schema. Easier to audit; less expressive (can't see request-time arguments).
- **Centralised policy engine.** OPA / Rego or similar evaluated for each field. Most consistent; slowest. Requires careful caching to keep latency manageable.

The cheat-sheet recommendation aligns with directive-based or middleware patterns: "validating requester authorization at both 'edges and nodes' of the schema."

### 5.3 Object-level (BOLA) in GraphQL

REST BOLA: `GET /orders/{id}` doesn't check whether the caller owns the order. GraphQL BOLA:

```graphql
query { order(id: 12345) { lineItems { ... } } }
```

The `order` resolver must check ownership. If `lineItems` is its own resolver that loads from the lineItems table by `order_id`, it must check too — the `lineItems` resolver can't trust that it was reached only via a properly-authorised `order` query.

The principle: **every resolver is a potential entry point.** It can be called by another resolver, by a fragment, by an alias, by a federation gateway. Authorise as if the resolver were the top-level endpoint.

### 5.4 Returning `null` for unauthorised fields

GraphQL convention is to return `null` (with an error in the `errors` array) when a field is unauthorised. This works for selective hiding (the response is still valid for authorised fields). Caveats:

- `null` returned at a non-nullable field bubbles up and nulls the parent. Schema design must accommodate this.
- The error message must not leak information ("you are not authorised to view this order") that confirms existence. Return a generic auth failure or simply `null`.

---

## 6. Mutations and privilege escalation

Mutations modify state. Their threat model overlaps REST writes but with GraphQL-specific failures.

- **Insufficient role separation on mutations.** Read role can execute writes if the resolver doesn't check. The cheat-sheet emphasis: distinguish read-only vs modification-enabled consumers; apply field-level controls on mutations.
- **Mass-assignment via input types.** GraphQL input types accept named fields. If the input type includes `isAdmin: Boolean`, and the resolver passes the input straight to the ORM, a regular user can mutate themselves to admin. Define input types with the *minimal* writable surface; never reuse the database-row shape as the input type.
- **Mutation chaining within one request.** A single GraphQL document can run multiple mutations in sequence. Race conditions and TOCTOU patterns are easier to trigger when one HTTP request executes multiple state-changing operations.
- **Mutation aliasing.** Aliasing `verifyCode` ten thousand times in one request is brute-forcing the code. As §2.3 — disable aliasing on sensitive mutations or apply per-credential rate limit.
- **Side-effect cost.** A mutation that triggers an e-mail, SMS, or third-party paid API call is Denial-of-Wallet susceptible. Rate-limit per credential per business flow (API6:2023).

---

## 7. Persisted queries

Persisted queries (also "trusted documents") move the query string from request-time to build-time. The client sends a hash; the server looks up the corresponding pre-approved query.

Benefits:

- No client-side query construction means no arbitrary attacker-controlled queries.
- The allow-list of permitted queries is a hard authorisation boundary.
- Smaller request payloads.

Threats specific to persisted queries:

- **Automatic Persisted Queries (APQ).** The client sends the hash; if the server doesn't know it, the server learns the query and stores it. The "learning" mode lets attackers register arbitrary persisted queries. Disable APQ learning in production; require all persisted queries be registered at build time.
- **Hash collision and substitution.** SHA-256 collision is not a threat. The threat is registering a hash and registration-time tampering. Sign persisted-query manifests; validate signatures at deployment.
- **Variables still attacker-controlled.** Persisted queries lock the query shape, not the variables. Authorisation, validation, and rate limiting on resolved fields remain necessary.

For high-assurance B2B APIs, persisted queries with a closed manifest are the strongest design. For public APIs and rapid-iteration first-party clients, plain queries with depth / complexity limits are the pragmatic default.

---

## 8. Federation — Apollo, Hasura

GraphQL federation composes multiple services' GraphQL schemas into a single super-schema served by a gateway. Apollo Federation 2.x is the dominant pattern; Hasura, GraphQL Mesh, Wundergraph offer alternatives.

### 8.1 Federation-specific trust model

The gateway routes parts of a query to subgraphs. Each subgraph is a separate service, often a separate trust domain. The threats:

- **Subgraph identity.** The gateway treats each subgraph as authoritative for its types. A compromised subgraph can return data outside its declared scope (a subgraph for `Products` returns user data via a poisoned `@key` field).
- **Subgraph-to-gateway authentication.** The gateway calls subgraphs. The gateway-subgraph link must be authenticated (mTLS, service-mesh identity). Default Apollo configuration ships unauthenticated.
- **End-user context propagation.** The gateway authenticates the caller. The subgraph must receive the caller context (claims, scope) to enforce authorisation. The propagation channel (headers, signed context) is its own trust-boundary crossing — see Apollo's `Context` documentation and `@external` / `@requires` semantics.
- **`@key` and entity resolution.** Federation lets subgraph A define an entity and subgraph B extend it with extra fields. Misconfigured `@key` resolution lets subgraph B return data for entities subgraph A wouldn't return for the same caller.
- **Schema composition errors.** A misconfigured composition step can expose internal fields meant to be subgraph-private. Composition rules MUST be reviewed before deployment; Apollo Studio composition validation is the canonical tool.

### 8.2 Hasura-specific threats

Hasura auto-generates a GraphQL API from a database schema. Threats:

- **Permissions misconfiguration on tables.** Hasura permissions are per-role, per-table, with row-level filters. A missing or overly-broad permission exposes the entire table. The Hasura console UI makes this dangerously easy.
- **Action and remote-schema authorisation.** Hasura Actions and Remote Schemas extend the API to external code. Authorisation on those extensions is separate from Hasura's table permissions.
- **`x-hasura-*` header trust.** Hasura's authorisation model relies on JWT claims mapped to `x-hasura-*` headers. The JWT validation must run *inside* Hasura or in a strictly-validating gateway — never trust headers set by upstream callers.
- **Inherited PostgreSQL access.** Hasura is a thin layer over Postgres. A misconfigured Postgres role grants more than Hasura intends. Audit the database role Hasura connects with.

---

## 9. Subscriptions and WebSocket-layer threats

GraphQL subscriptions deliver server-pushed updates over WebSocket (typically the `graphql-ws` or `graphql-transport-ws` protocol). The WebSocket layer adds threats:

- **WebSocket origin checks.** The initial WebSocket handshake is subject to the same Origin checks as cross-origin requests, but many implementations skip the check. Add CORS-equivalent origin validation.
- **Authentication on connection vs message.** Some implementations authenticate the WebSocket open; subsequent messages inherit the auth. Others re-authenticate each message. Long-lived WebSockets that don't re-authenticate are vulnerable to long-after-token-revocation use.
- **Subscription resource exhaustion.** Each subscription holds a connection; many subscriptions × many clients exhaust connection pools. Apply per-credential subscription quotas.
- **Subscription authorisation.** Each subscription must authorise the subscription target. A user subscribing to `userUpdates(userId: 1234)` must own user 1234.

---

## 10. STRIDE on a GraphQL endpoint

| STRIDE | GraphQL manifestation |
|---|---|
| **S**poofing | JWT / API-key threats per `oauth2-and-oidc-threats.md`; WebSocket-handshake auth bypass on subscriptions |
| **T**ampering | Mass assignment via input types; mutation chaining with TOCTOU; persisted-query manifest tampering at build time |
| **R**epudiation | Mutation audit gap (multi-mutation per request — which one ran first?); field-level audit gap (which fields were returned?) |
| **I**nformation Disclosure | Introspection enabled; field suggestion messages; field-level BOPLA; deprecated-field over-exposure; verbose error messages with stack traces |
| **D**enial of Service | Query depth, query complexity, alias overloading, batch abuse, N+1 amplification, subscription flooding, Denial-of-Wallet on resolver-triggered third-party calls |
| **E**levation of Privilege | Missing field-level authorisation; BFLA on mutations; federation gateway propagating wrong context to subgraph; Hasura permissions over-broad |

---

## 11. Defences and cross-references

### 11.1 The defensive checklist

1. **Disable introspection and GraphiQL in production** unless intentionally public.
2. **Disable field-suggestion error messages** in production.
3. **Set a maximum query depth** (default 7-10). Reject before execution.
4. **Apply query complexity scoring** with a per-request budget and per-credential quota.
5. **Cap alias count** per query (default ≤ 20). Disable aliasing on sensitive mutations.
6. **Cap batch size** per HTTP request; disable batching on sensitive mutations.
7. **Authorise per-field** in every resolver — directive, middleware, or centralised policy.
8. **Define minimal input types** for mutations; never reuse ORM model shapes.
9. **Rate-limit at the resolver level**, not just at the HTTP level.
10. **Validate JWT claims and audience** per `oauth2-and-oidc-threats.md` §5.
11. **Audit federated subgraph composition** before deployment; authenticate gateway-to-subgraph traffic with mTLS.
12. **For Hasura**, lock down per-role per-table permissions; validate JWT inside Hasura; audit the underlying Postgres role.
13. **Consider persisted queries** for stable / B2B / mobile clients; require build-time registration; disable APQ learning in production.
14. **Apply WAF rules** that recognise GraphQL queries — see `api-mitigations.md` §10.

### 11.2 Live sources

- **OWASP GraphQL Cheat Sheet** — `cheatsheetseries.owasp.org/cheatsheets/GraphQL_Cheat_Sheet.html`.
- **GraphQL specification** — `spec.graphql.org`. Latest release September 2025 (the first since October 2021); the working draft is a moving target.
- **Apollo Federation security guide** — `apollographql.com/docs/federation/`.
- **Hasura security best practices** — `hasura.io/docs/latest/deployment/security/`.
- **GraphQL Armor** — `escape.tech/graphql-armor/` — opinionated middleware bundle for the defences above.

*Cross-references:*
- For the API extension orientation, see `api-security-overview.md`.
- For OWASP API Top 10 entries that GraphQL amplifies (API4, API5, API3), see `owasp-api-top10.md`.
- For OAuth / JWT validation upstream of the GraphQL endpoint, see `oauth2-and-oidc-threats.md`.
- For REST analogues of BOLA, mass assignment, see `rest-api-design-threats.md` §§2, 3.
- For consolidated mitigations including gateway-layer GraphQL inspection, see `api-mitigations.md`.
- For STRIDE foundations, see `stride.md`.
