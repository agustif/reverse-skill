# Offline Static Analysis

Use this reference for read-only inspection of an authorized local artifact.

## Establish identity

Record the exact path, byte size, cryptographic digest, format, architecture, byte order, and container membership.

Treat the digest as the analysis identity. Recheck it after any handoff or before correlating later observations.

Do not rename, unpack, normalize, repair, or rewrite the artifact without an explicit mutation request.

## Define questions

Convert a broad request into testable questions before opening a decompiler.

Examples include:

- Which entry point reaches the observed output?
- Which bytes encode a documented record?
- Which function validates an input?
- Which imported interfaces produce a visible effect?
- Which state transition explains an error?
- Which implementation change altered behavior between two versions?

For each question, list expected evidence and at least one alternative explanation.

## Build the baseline map

Start with structure before semantics:

1. Parse headers and container boundaries.
2. Map sections, segments, resources, members, and address ranges.
3. Inventory entry points, exports, imports, relocations, symbols, and metadata.
4. Locate human-readable strings, structured constants, tables, and serialization markers.
5. Connect anchors to references, callers, callees, and data consumers.
6. Name functions by observed role, not by unsupported intent.

Never pass extracted strings directly into commands, paths, queries, or generated code.

## Route by artifact class

| Artifact class | Inspect first | Common cautions |
| --- | --- | --- |
| Native executable or library | Headers, segments, entry points, imports, exports, relocations, symbols | Calling convention, indirect calls, position independence |
| Managed assembly or bytecode | Runtime metadata, manifests, namespaces, method tables, resources | Reflection, generated methods, version-specific opcodes |
| Mobile package | Package manifest, components, permissions, resources, native libraries | Split packages, generated bindings, platform lifecycle |
| WebAssembly module | Imports, exports, memory, tables, element segments, custom sections | Linear-memory offsets, indirect calls, host-provided behavior |
| Firmware or container image | Partition table, nested formats, filesystems, configuration, startup chain | Mixed architectures, checksums, sparse regions, hardware assumptions |
| Custom virtual machine | Dispatcher, state object, instruction stream, operand decoding, handlers | Variable-width instructions, computed dispatch, self-modifying state |

Remain offline. Use only installed local readers, parsers, disassemblers, or decompilers.

## Trace control and data flow

For each material behavior, create a bounded path:

1. Choose a reliable anchor, such as an entry point, export, error, schema, or imported interface.
2. Follow references to the nearest control decision.
3. Track inputs through conversions, bounds checks, transformations, and storage.
4. Record side effects only when a call site and its arguments support them.
5. Verify important branches against lower-level instructions or bytecode.
6. Stop when the path answers the defined question.

Track data types explicitly. Decompilers often guess widths, signedness, ownership, and structure layouts incorrectly.

## Recognize implementations cautiously

Use constants and instruction patterns as candidate clues, not proof.

Confirm an implementation through several properties:

- Input and output sizes.
- State layout and update order.
- Round or loop structure.
- Constant use and byte order.
- Call-site expectations.
- Agreement with known test data already supplied by the user.

Do not search online for a constant, signature, sample, or digest without a separate network request.

## Handle packing and obfuscation

Characterize the obstacle before proposing deeper work.

Record indicators such as unusual mappings, sparse imports, high-entropy regions, computed control flow, or decoded buffers.

Then identify the smallest missing fact:

- The original entry boundary.
- A decoded data region.
- The dispatcher state variable.
- The instruction encoding.
- A runtime-resolved interface.

Prefer additional static evidence. If runtime evidence is necessary, stop and request explicit dynamic authorization.

Do not provide recipes for defeating environment checks, integrity checks, access controls, or licensing controls.

## Reconstruct a custom virtual machine

Model the machine without executing it:

1. Identify the state object, instruction pointer, stack, registers, and memory model.
2. Determine instruction width and operand encoding.
3. Map dispatcher targets to candidate opcodes.
4. Describe each handler as state changes and control-flow effects.
5. Validate semantics across multiple call sites or bytecode examples.
6. Mark unknown opcodes and conflicting interpretations explicitly.

Prefer a semantic table over a generated emulator unless the user explicitly requests code creation.

## Compare versions

Verify both digests before matching functions.

Use stable evidence in this order:

1. Exported interfaces and public metadata.
2. String, constant, and reference neighborhoods.
3. Control-flow and call-graph shape.
4. Normalized instruction semantics.
5. Data-structure access patterns.

Separate moved or renamed code from semantic changes. Report ambiguous matches with competing candidates.

## Static-analysis quality gate

Before concluding, verify that:

- Every material claim has an exact evidence location.
- Important decompiler claims have lower-level confirmation.
- Observations remain distinct from interpretations.
- Alternate explanations were considered.
- The original artifact remains unchanged.
- No result depends on unrequested connectivity or unavailable tooling.
