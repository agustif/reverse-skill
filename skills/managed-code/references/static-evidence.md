# Managed Code Static Evidence

Load only the section matching the supplied format.

## JVM artifacts

Record:

- class-file and archive versions;
- class, interface, module, nest, record, and sealed-type relationships;
- field and method descriptors, generic signatures, annotations, and declared exceptions;
- constant-pool references, method handles, bootstrap methods, and dynamic constants;
- code attributes, exception tables, stack-map frames, line tables, and local-variable metadata; and
- archive members, manifests, service declarations, multi-release variants, signatures, and bundled resources.

Build method control flow from instruction offsets and explicit exception edges.
Treat reflection, service loading, dynamic invocation, native methods, generated names, and absent classes as unresolved boundaries.
Never initialize a class to learn a constant or resolve a call.

## WebAssembly artifacts

Record:

- module or component encoding version and declared proposals;
- type, import, function, table, memory, global, export, start, element, code, and data sections;
- component-model types, aliases, instances, canonical operations, and imports or exports when present;
- custom, name, producer, linking, relocation, and debug sections; and
- validation failures, malformed lengths, unknown sections, and feature assumptions.

Build function control flow from structured blocks and branch targets.
Record imported calls and indirect table calls as unresolved unless static indices prove a bounded target set.
Do not instantiate a module or invoke its start function.

## Evidence and confidence

Anchor evidence to archive member plus bytecode offset, or section plus byte offset.
Use high confidence for directly decoded metadata or instruction behavior corroborated by a consumer.
Use medium confidence for a static-flow inference with bounded unresolved edges.
Use low confidence for names, strings, debug data, or one unsupported parser result alone.

List missing local dependencies by identifier only. Do not search for or retrieve them.
