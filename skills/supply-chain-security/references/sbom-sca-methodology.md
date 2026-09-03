# SBOM and Provenance Review

Review supplied metadata locally. Do not resolve packages, contact registries, or upload artifacts without explicit current user intent.

## SBOM identity

- Record the SBOM format, specification version, generator, timestamp, and described artifact.
- Verify that the artifact name, version, and digest match the review subject.
- Distinguish source, build, runtime, development, optional, and bundled components.
- Treat missing fields as unknown, not as evidence that a component is absent.

## Component quality

- Prefer stable package identifiers, exact versions, supplier or origin, and cryptographic hashes.
- Review duplicate identities, ambiguous names, version aliases, and components without relationships.
- Compare direct declarations, lockfile resolutions, vendored code, and generated artifacts.
- Flag dependencies sourced from mutable branches, local paths, unexpected hosts, or unpinned references.

## Relationship coverage

- Confirm that the root artifact connects to its components.
- Review transitive dependencies, bundled components, generated code, and build tools when relevant.
- Record whether the SBOM is complete, partial, filtered, or of unknown coverage.

## Provenance

- Bind the attestation subject digest to the artifact under review.
- Identify the builder identity, source revision, build definition, parameters, and declared dependencies.
- Check whether untrusted contributors can change workflows, build inputs, signing context, or release destinations.
- A valid signature proves control of a key, not correctness of the build or trustworthiness of the signer.

## Vulnerability claims

- Anchor each claim to the component identity, affected range, and evidence date supplied.
- Distinguish package presence from reachability and exploitable configuration.
- Distinguish unknown version, not affected, fixed, mitigated, and accepted risk.
- Do not claim current vulnerability status without an explicitly authorized current data source.

## Output

Report artifact identity, SBOM coverage, provenance binding, dependency drift, trust-boundary risks, evidence gaps, and prioritized controls.
