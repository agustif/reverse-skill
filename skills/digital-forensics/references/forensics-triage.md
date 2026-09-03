# Offline Forensics Triage

Apply this checklist only to evidence already supplied for authorized analysis.

## Intake

- Record the evidence identifier, source description, format, size, and expected provenance.
- Preserve acquisition hashes and chain-of-custody records when available.
- Note whether the artifact is original, copied, transformed, partial, or unknown.
- Work read-only. Any copy, extraction, conversion, or mount requires explicit current user intent.

## Integrity

- Prefer SHA-256 for local fixity checks.
- Compare observed and recorded digests without overwriting either value.
- Treat unexplained differences as an integrity issue.
- Do not use an external hash or reputation service without explicit current intent.

## Structure

- Identify containers, partitions, filesystems, archives, databases, and log formats.
- Record parser warnings, truncation, unsupported features, and recovery assumptions.
- Never execute recovered binaries, scripts, macros, shortcuts, or embedded commands.

## Timeline

- Retain original timestamp values and timezones.
- Add normalized UTC values as separate fields.
- Distinguish recorded event time, ingestion time, filesystem metadata, and analyst inference.
- Check clock skew, daylight-saving transitions, duplicate events, and retention gaps.

## Interpretation

- Cite offsets, record identifiers, event IDs, or paths within the evidence image.
- Label carved, deleted, reconstructed, decoded, and inferred content.
- Correlate independent sources before asserting causality or identity.
- Record plausible benign explanations and evidence that would distinguish them.

## Handoff

- State scope, integrity status, methods, observations, interpretations, limitations, and unresolved questions.
- Redact unrelated credentials, personal data, customer identifiers, and private host paths.
- Return findings inline unless the user explicitly requests a file.
