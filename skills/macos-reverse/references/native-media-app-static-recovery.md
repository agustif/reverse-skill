# Native media application static recovery

Use this sequence for an authorized macOS application combining Objective-C, embedded Go, local HTTP media serving, and FFmpeg-family payloads.

## Evidence ladder

1. Fingerprint the bundle, main binary, Info.plist, architectures, code signature, notarization, entitlements, and minimum OS.
2. Inventory every Mach-O, framework, helper, media binary, and acknowledgement before inferring architecture.
3. Enumerate Objective-C classes and methods as a census, then cluster discovery, session, media, product, UI, update, and licensing responsibilities.
4. Check `__gopclntab`, `__go_buildinfo`, and related sections before treating an apparently Objective-C binary as single-language.
5. Use GoReSym for version, packages, functions, types, and paths. Record addresses before decompilation.
6. Recover protocol endpoints and message vocabulary through symbols, constants, strings, selectors, and xrefs.
7. Decompile a deliberately small address set covering process entry, connection, play, state polling, media routing, and queue scheduling.
8. Separate implemented static surfaces from observed runtime behavior in a coverage ledger.

## High-signal class clusters

- Receiver discovery and device capabilities
- Receiver-specific retained sessions
- Pair setup, pair verification, and encrypted transport
- Local HTTP server and route handlers
- Master, media, subtitle, and I-frame playlists
- Segment scheduling, deduplication, anticipation, and cache
- Movie, playlist, history, resume, audio, and subtitle state
- Native menus, automation, media keys, drag and drop, and lifecycle
- Update, licensing, keychain, telemetry, commerce, and service APIs

## Mixed-runtime warning

Objective-C selectors describe orchestration well but can hide a cryptographic or protocol island compiled from Go.

Do not stop at the imported framework list. Inspect Mach-O sections and Go runtime metadata.

## Anti-analysis warning

An imported `ptrace` symbol is only a lead. Confirm the caller and request value.

On macOS, `ptrace(0x1f, 0, 0, 0)` before `NSApplicationMain` is `PT_DENY_ATTACH` at process entry.

Record the condition without bypassing it unless dynamic analysis is explicitly authorized.

## Reporting boundary

A deep static pass can establish class surfaces, protocol vocabulary, selected call flows, and trust boundaries.

It cannot establish exact network traffic, receiver-specific branches, timing, performance, or failure recovery.

Use `Evidence -> Finding -> Path` records and preserve every runtime-only claim as candidate until independently observed.
