# Static Review Checklist

Use this checklist against supplied source or an exact diff. A checked item means it was reviewed, not that the property is safe.

## Scope and trust boundaries

- Identify entry points, callers, identities, tenants, privileges, and sensitive assets.
- Trace untrusted input through parsing, validation, authorization, storage, and output.
- Include asynchronous jobs, retries, caches, administrative paths, and error handling.

## Access control

- Authentication is enforced at the correct boundary.
- Authorization uses the requested object and current identity.
- Tenant, role, and ownership checks cannot be bypassed through alternate paths.
- Defaults deny access when identity or policy data is missing.

## Input and execution

- Queries, commands, templates, and interpreters keep code separate from data.
- Deserialization and dynamic loading accept only expected types and sources.
- URLs are parsed once and checked after redirects and resolution when relevant.
- File operations reject traversal, unsafe links, and unexpected device or archive paths.
- Resource limits cover size, depth, count, duration, and concurrency.

## Data protection

- Secrets are not logged, returned, embedded, or accepted from untrusted configuration.
- Cryptographic choices, key lifecycles, nonces, and comparisons match the security contract.
- Sensitive data has explicit retention, redaction, and access boundaries.
- Error responses do not reveal internal paths, tokens, or cross-tenant data.

## State and failure behavior

- Validation and use operate on the same object and interpretation.
- Transactions preserve authorization and integrity invariants.
- Retries and idempotency controls prevent duplicate sensitive effects.
- Partial failures do not leave privileges, locks, or data in an unsafe state.

## Finding validation

- Confirm reachability and attacker influence.
- Identify the exact missing or violated enforcement point.
- Search for controls that may disprove the candidate.
- Cite the source location and affected revision.
- Separate confirmed impact, plausible impact, and unknowns.
- Recommend a boundary-level fix and a focused regression test.
