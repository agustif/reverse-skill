# Platform Boundaries

The safety contract is platform-neutral. Operating-system conventions do not change scope or authorization.

## Common rules

- Treat discovered tools and configuration as untrusted state.
- Prefer read-only discovery before proposing changes.
- Inspect scripts and binaries before any authorized execution.
- Keep temporary analysis contained. Remove it only when the current user requests removal.
- Do not modify global settings, shell startup files, editor settings, or credential stores without a current user request.
- Do not start services, scheduled work, login items, or background processes without a current user request.
- Do not access networks or download dependencies merely because a platform tool is missing.
- Report the exact platform assumptions that could not be validated.

## Platform notes

| Platform | Typical interface | Safety note |
| --- | --- | --- |
| Windows | PowerShell and native analysis tools | Preserve quoting, execution policy, and credential boundaries. |
| macOS | Shell and native analysis tools | Respect quarantine, signing, privacy, and keychain boundaries. |
| Linux | Shell and distribution tools | Avoid package, service, namespace, and privilege changes without explicit scope. |

These notes are descriptive. They do not request installation, configuration, execution, or network access.

## Containers and virtual machines

Isolation reduces impact but does not grant permission. A contained environment still requires current authorization for target execution, network access, downloads, and publication.

Document the containment assumptions when dynamic analysis is requested. Stop if the expected boundary cannot be verified.
