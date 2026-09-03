# Retained specialist index

This catalog mirrors the route targets in `config/routing.json`. Selection does not authorize any action.

| Route ID | Skill path | Purpose |
| --- | --- | --- |
| `apk-reverse` | `apk-reverse/SKILL.md` | Android package structure, bytecode, manifests, and application behavior |
| `artifact-triage` | `artifact-triage/SKILL.md` | Inert identification and classification of unknown local artifacts |
| `binary-diff` | `binary-diff/SKILL.md` | Cross-version binary comparison and symbol migration |
| `browser-extension-reverse` | `browser-extension-reverse/SKILL.md` | Chrome, Firefox, and compatible extension analysis |
| `case-review` | `case-review/SKILL.md` | Read-only review of evidence packages and report traceability |
| `code-audit` | `code-audit/SKILL.md` | Source-code security review and static-analysis guidance |
| `diagram-generator` | `diagram-generator/SKILL.md` | Technical diagrams from supplied facts and structures |
| `digital-forensics` | `digital-forensics/SKILL.md` | Memory, disk, traffic, timeline, and incident artifact analysis |
| `docs-generator` | `docs-generator/SKILL.md` | Technical documentation and security report preparation |
| `dotnet-reverse` | `dotnet-reverse/SKILL.md` | Managed .NET assemblies, intermediate language, and NativeAOT analysis |
| `firmware-reverse` | `firmware-reverse/SKILL.md` | Offline analysis of supplied firmware images, filesystems, and boot components |
| `ghidra-reverse` | `ghidra-reverse/SKILL.md` | Ghidra-specific reverse-engineering guidance |
| `go-rust-reverse` | `go-rust-reverse/SKILL.md` | Go and Rust binary structure and symbol recovery |
| `hardware-security` | `hardware-security/SKILL.md` | Hardware interfaces, acquisition planning, and firmware handoff |
| `ida-reverse` | `ida-reverse/SKILL.md` | IDA-specific disassembly and decompilation guidance |
| `js-reverse` | `js-reverse/SKILL.md` | JavaScript bundles, browser behavior, and client-side protocol logic |
| `macos-reverse` | `macos-reverse/SKILL.md` | Mach-O, application bundles, signing, and Apple platform artifacts |
| `malware-analysis` | `malware-analysis/SKILL.md` | Static and behavioral analysis of suspected malicious software |
| `managed-code` | `managed-code/SKILL.md` | JVM bytecode and WebAssembly modules, excluding .NET assemblies |
| `mobile-reverse` | `mobile-reverse/SKILL.md` | Cross-platform Android and iOS application analysis |
| `protocol-reverse` | `protocol-reverse/SKILL.md` | Binary protocols, captures, schemas, and message formats |
| `radare2` | `radare2/SKILL.md` | radare2-specific binary inspection and analysis guidance |
| `reverse-engineering` | `reverse-engineering/SKILL.md` | General compiled, packed, obfuscated, bytecode, and unknown-format analysis |
| `supply-chain-security` | `supply-chain-security/SKILL.md` | Dependencies, build provenance, SBOMs, CI pipelines, and images |
| `thick-client` | `thick-client/SKILL.md` | Desktop application storage, IPC, updates, and trust boundaries |
| `threat-hunting` | `threat-hunting/SKILL.md` | Defensive hunting, detection logic, and telemetry analysis |
| `threat-intelligence` | `threat-intelligence/SKILL.md` | Public-source threat research and IOC enrichment |

Requests outside these purposes receive no route. Unknown artifacts use `artifact-triage`. Clearly in-domain but nonspecific reverse work uses `reverse-engineering`.
