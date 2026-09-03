# Evidence to finding to path

Use this optional structure when the user requests a reviewable analysis record or report. Do not create a report, case directory, journal, or persistent record merely because a route was selected.

## Evidence

Evidence is an observed fact with enough provenance to review it.

Record only what the requested output needs:

- Evidence ID
- Source artifact or location
- Collection method
- Observation
- Relevant timestamp or version
- Integrity value when useful and available
- Limitations

Separate direct observation from interpretation. Do not include secrets or unrelated personal data.

## Finding

A finding is a claim supported by evidence.

Useful fields include:

- Finding ID and concise title
- Evidence IDs
- Reasoning from evidence to claim
- Confidence and uncertainty
- Impact within the user's stated scope
- Reproduction or verification steps when requested and safe

Do not state an inference as a confirmed fact. Absence of evidence in the reviewed material is not proof that a condition does not exist.

## Path

A path connects findings into a sequence, dependency, or causal explanation.

Useful fields include:

- Path ID
- Ordered finding IDs
- Preconditions
- Trust or data boundaries crossed
- Observed steps versus hypothetical steps
- Missing evidence that would confirm or reject the path

A hypothetical path does not authorize testing it. Artifact execution, live process attachment, device interaction, network access, target mutation, destructive change, and publication remain separate capabilities.

## Compact Markdown form

```markdown
### E-01: <observation>
- Source: <artifact and location>
- Method: <method and explicitly authorized capabilities>
- Observation: <directly observed fact>
- Limitations: <gaps>

### F-01: <claim>
- Evidence: E-01
- Reasoning: <why the evidence supports the claim>
- Confidence: <low, medium, or high>
- Impact: <bounded impact>

### P-01: <sequence or dependency>
- Findings: F-01 -> F-02
- Preconditions: <required conditions>
- Status: <observed, partly observed, or hypothetical>
- Missing evidence: <what remains unverified>
```

The format supports review. It is not a required workflow and creates no authority beyond the user's current request.
