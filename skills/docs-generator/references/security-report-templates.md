# Defensive Report Structures

Use the smallest structure that answers the user's question. Draft inline unless the user explicitly requests a file.

## Technical finding

```markdown
# Finding: <concise title>

## Scope
<affected revision, component, or artifact>

## Observation
<directly observed behavior with exact evidence locators>

## Analysis
<reasoning that connects the evidence to the finding>

## Preconditions
<conditions required for the behavior>

## Impact
<supported consequence and affected boundary>

## Remediation
<smallest durable correction>

## Validation
<bounded regression-test or verification guidance>

## Limitations
<unknowns, exclusions, and confidence>
```

## Forensics summary

```markdown
# Forensics Summary

## Question and scope
## Evidence inventory and integrity
## Methods
## Timeline
## Observations
## Interpretations
## Alternative explanations
## Limitations and evidence gaps
## Recommended next evidence
```

## Malware triage summary

```markdown
# Static Malware Triage

## Scope and authorization
## Artifact identity and SHA-256
## Format and structural observations
## Static indicators
## Inferred capabilities and confidence
## Defensive detection opportunities
## Limitations
```

## Threat-intelligence brief

```markdown
# Intelligence Brief

## Intelligence requirement
## Key judgments
## Source and claim matrix
## Corroborated indicators
## Alternative explanations
## Confidence and gaps
## Defensive implications
```

## Evidence table

| ID | Source locator | Observation | Integrity or provenance | Supports |
|---|---|---|---|---|

## Claim language

- Use `observed` for direct evidence.
- Use `supported` for a conclusion backed by multiple observations.
- Use `inferred` for reasoned but incomplete conclusions.
- Use `unknown` when the supplied evidence cannot answer the question.
- Never replace uncertainty with stronger wording for presentation value.

## Redaction

Replace sensitive values with stable placeholders such as `<credential-redacted>` or `<private-path-redacted>`. Preserve only the minimum context required to understand the evidence.
