---
name: macos-native-media-app-static-recovery-2026-09-01
description: Authorized static recovery of a native macOS media application containing Objective-C product orchestration, an embedded Go secure-session island, local HLS routing, and FFmpeg payloads.
metadata:
  type: project
---

# Native macOS media application: Objective-C, Go, HLS, and FFmpeg recovery

**Date**: 2026-09-01

**Target**: Authorized owner-operated commercial media application

**Scope**: Offline static analysis only

## Reusable outcome

The application was not one monolithic media player.

Its strongest boundary was a native product shell around receiver-specific sessions, local media delivery, and a focused Go cryptographic subsystem.

## Process

1. Fingerprint bundle metadata, signatures, notarization, entitlements, architectures, and embedded Mach-O files.
2. Enumerate Objective-C classes and selectors with radare2 before selecting decompilation targets.
3. Detect Go runtime sections and recover packages, functions, types, and paths with GoReSym.
4. Cluster native classes into discovery, receiver sessions, HLS routes, transcoding, product state, UI, update, licensing, and trust boundaries.
5. Decompile process entry and selected AirPlay, polling, keepalive, route, queue, and anticipation functions with Ghidra.
6. Normalize observations into Evidence, Findings, and call-flow Paths.
7. Maintain a separate coverage ledger so static conclusions never become behavioral claims.

## High-signal evidence

- `E-004`: Objective-C class and method census isolated the application-owned surface.
- `E-005`: GoReSym recovered the secure pairing and framed-session island.
- `E-011`: Ghidra confirmed debugger denial at entry and selected control and scheduling flows.

## Core finding

A mixed Objective-C and Go Mach-O can present almost all product architecture through Objective-C metadata while hiding protocol cryptography in Go runtime tables.

Both surfaces must be recovered before drawing trust or session boundaries.

## Reusable call-flow pattern

`native product state -> capability model -> receiver-specific retained session -> secure transport -> local media server -> bounded segment scheduler -> state events back to product state`

## Friction and fixes

1. A skill installed from only its nested `skills/` directory omitted root policy and sidecars.
2. The Bash case initializer used `grep -q` pipelines under `pipefail`; early pipeline termination silently preserved the R0 fallback.
3. Ghidra rejected a project path containing a hidden path element; a visible symlink retained physical data inside the approved scratch workspace.
4. Parallel headless readers contended on the same Ghidra project lock; serialize project access or use independent read-only copies.
5. A Ghidra Objective-C analyzer worker raised an exception, while overall analysis and selected decompilations still completed and saved successfully.

## Safety boundary

No application launch, receiver traffic, debugger bypass, binary modification, license inspection, user media inspection, or credential extraction occurred.

A hardcoded credential was noted only as `{api_key}` and never recorded.

## Tooling

| Tool | Purpose |
|---|---|
| codesign, spctl, stapler, otool | Bundle trust and dependency baseline |
| radare2 6.1.4 | Objective-C census, strings, xrefs, and address selection |
| GoReSym 3.4 | Go version, packages, symbols, and types |
| Ghidra 12.1.3 | Selected decompilation and call-flow confirmation |

## Completion boundary

The static surface was deeply mapped and formally reviewed.

Behavioral completeness remains a separate dynamic phase requiring explicit scope and owned receivers.
