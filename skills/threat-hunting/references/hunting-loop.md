# Defensive Hunting Checklist

## Hypothesis

- State one falsifiable behavior and its expected evidence.
- Define the environment, entities, time range, and exclusions.
- List plausible benign explanations before interpreting results.

## Telemetry fitness

- Confirm source coverage, retention, timestamp meaning, schema, and parser behavior.
- Identify missing sensors, dropped events, sampling, and field normalization.
- Treat absence of telemetry as unknown unless coverage is demonstrated.

## Query review

- Use only fields present in the supplied schema.
- Keep the query bounded by time, entity, or event class.
- Avoid external enrichment, response actions, and unsupported assumptions.
- Explain how each filter affects false negatives and false positives.

## Evaluation

- Record supporting evidence and counterevidence.
- Correlate independent sources where available.
- Separate suspicious behavior from identity or attribution claims.
- State confidence and what additional evidence could change it.

## Handoff

- Return query drafts inline by default.
- Recommend detection changes and response criteria without executing them.
- Require explicit current user intent for live queries, file writes, or provider actions.
