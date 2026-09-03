# Safe Artifact Inspection

Use this reference for containers, recursive formats, or malformed inputs.

## Establish an inspection envelope

Record limits before invoking a parser. Use stricter values when the artifact is unusually large, structurally inconsistent, or already suspected to be hostile.

| Limit | Conservative starting point | Stop signal |
| --- | --- | --- |
| Wall time | 60 seconds per parser | Timeout or stalled progress |
| Memory | 512 MiB per parser | Limit reached or rapid growth |
| Listed members | 10,000 | Further entries remain |
| Displayed names | 200 | Summarize the remainder |
| Nesting depth | 3 container layers | Another container appears |
| Declared expanded bytes | 1 GiB cumulative | Total exceeds the bound |
| Compression ratio | 100 to 1 per member | Ratio exceeds the bound |

Adjust limits to the user's stated scope and available resources. If the environment cannot enforce a necessary limit, stop and report that gap.

## Inspect without extraction

- Prefer header reads and archive-directory listings.
- Cap displayed strings and escape control characters.
- Compare declared sizes with container size and parser observations.
- Record malformed headers, overlapping ranges, duplicate entries, truncation, and inconsistent checksums.
- Inspect only enough nested metadata to identify the next layer.
- Treat parser crashes, excessive allocation, repeated recursion, and inconsistent results as evidence about parser risk, not permission to continue.

## Review member destinations

For each relevant member, assess the normalized destination without writing it:

- reject absolute paths and parent traversal;
- normalize both slash styles and repeated separators;
- detect names that differ only by case or Unicode normalization;
- detect symbolic links, hard links, devices, and pipes;
- detect links whose targets leave the intended root;
- detect a regular file that would replace a directory, or the reverse; and
- detect duplicate final destinations after normalization.

## Handle an authorized extraction request

Treat extraction as a separate operation requiring a current, explicit request.
Use a fresh bounded destination, reject unsafe entries before writing, disable link following, preserve the original, and retain the same resource limits.
Do not execute, preview through an active application, or open extracted content automatically.

Record which members were accepted, rejected, or skipped and why.
