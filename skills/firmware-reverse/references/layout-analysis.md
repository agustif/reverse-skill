# Firmware Layout Analysis

Use this reference after basic image identification.

## Build a layered inventory

Work from the outermost image inward:

1. Record container headers, version fields, checksums, signatures, and declared region counts.
2. Map partitions or segments before inspecting their contents.
3. Identify compression, encryption, sparse encoding, filesystems, kernels, ramdisks, and device trees.
4. Inspect nested layers only within declared parser and resource limits.
5. Preserve an evidence link from every nested observation to its parent byte range.

Use one region ledger:

| Region | Parent | Start offset | Width | Alignment | Candidate type | Direct evidence | Confidence |
| --- | --- | ---: | ---: | ---: | --- | --- | --- |

Reject a proposed layout when its arithmetic exceeds the parent range. Record unexplained gaps, overlaps, repeated headers, erased areas, and appended data.

## Inspect filesystem images statically

Record format, version, block size, volume size, root metadata, feature flags, and parser support.
Use bounded directory listings when available without mounting or extraction.
Summarize configuration categories, startup declarations, service definitions, update records, certificates, and executable inventories.
Record the presence and consumer of sensitive values without reproducing those values.

Do not infer active device state from an image alone. Mark timestamps, enabled flags, default configuration, and service declarations as image evidence only.

## Trace static relationships

For a boot question, correlate boot records with referenced kernel, ramdisk, device-tree, and configuration regions.
For an update question, correlate manifests, version constraints, digest records, signature metadata, target partitions, and rollback indicators.
For a service question, correlate init declarations, configuration references, executable metadata, and required libraries without running them.

## Handle ambiguity

Keep alternative layouts when magic values are weak, headers are damaged, or field byte order is uncertain.
State the observation that would distinguish each alternative.
Lower confidence when a conclusion depends on filenames, isolated strings, a single parser, or inferred offsets.
