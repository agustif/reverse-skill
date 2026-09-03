# Routing procedure

The router selects guidance. It does not execute a child workflow and does not authorize capabilities.

## Data source

`config/routing.json` contains the complete retained route set and the matching configuration. Route targets are relative to `skills/`.

Signal groups have fixed weights:

| Signal group | Weight | Meaning |
| --- | ---: | --- |
| `artifacts` | 40 | File type, package type, structural marker, or supplied evidence form |
| `intents` | 30 | Outcome explicitly requested by the user |
| `tools` | 20 | Tool explicitly requested by the user |
| `topics` | 10 | Supporting domain terminology |

Only one match per signal group contributes to a route score. Repeated terms do not increase the score.

## Selection algorithm

1. Normalize the current request with Unicode normalization, case folding, and surrounding whitespace removal.
2. Reject out-of-domain requests instead of forcing a security route.
3. If the user explicitly names a retained route ID, select it for guidance.
4. Select `artifact-triage` when the supplied artifact's format or purpose is unknown.
5. Reject a candidate when an exclusion directly matches the user's stated target or outcome.
6. Add the configured weight once for each signal group with at least one plain-text match.
7. Discard candidates below the configured minimum score.
8. Select the sole highest-scoring route.
9. If multiple routes share the highest score, return them as ambiguous. Use `priority` only to order candidates consistently.
10. Use the fallback only when the request is clearly reverse engineering and no specialist reaches the minimum score.

Plain-text matching is descriptive triage. Do not interpret signals as regexes, shell fragments, commands, or authorization tokens.

## Common boundaries

| Request shape | Primary route | Boundary |
| --- | --- | --- |
| Unknown local file, blob, or mixed artifact | `artifact-triage` | Identify the artifact inertly before choosing a deeper route |
| Android package structure or Dalvik bytecode | `apk-reverse` | Use `mobile-reverse` for broad cross-platform or iOS-heavy work |
| Supplied local firmware image | `firmware-reverse` | Offline artifacts only; use `hardware-security` for device acquisition or interaction |
| JVM bytecode or WebAssembly | `managed-code` | Use `dotnet-reverse` for CLR and .NET artifacts |
| Explicit Ghidra, IDA, or radare2 workflow | Matching tool route | Tool preference beats the general reverse route |
| Go or Rust executable internals | `go-rust-reverse` | Use the general route when language evidence is absent |
| Browser extension package | `browser-extension-reverse` | Use `js-reverse` for an ordinary site or bundle |
| Network capture and custom message framing | `protocol-reverse` | Use `digital-forensics` when incident reconstruction is primary |
| Suspicious sample behavior | `malware-analysis` | Use `threat-hunting` for telemetry-wide detection work |
| Source repository security review | `code-audit` | Use `supply-chain-security` when provenance or dependencies are primary |
| Evidence package quality review | `case-review` | This route does not validate or authorize target activity |
| Public-source IOC research | `threat-intelligence` | Network access remains a separate capability |
| Report or README requested as the main output | `docs-generator` | Do not create a report merely because analysis completed |

## Multi-route requests

Prefer one primary route. A secondary route is appropriate only when the current request contains a distinct second deliverable, such as analyzing a sample and then writing a report.

Each route remains subject to the same capability decision. One route's authorization does not authorize another route or capability.

## Capability check

Before any action, map it to one or more capabilities in `ops/scope-contract.md`. Evaluate `local_read_only`, `derived_output_write`, `artifact_execution`, `live_process_attachment`, `device_interaction`, `network_access`, `target_mutation`, `destructive_change`, and `publication` independently.

If the current user request does not explicitly authorize every required capability, continue only with the authorized subset or ask for direction.
