# Contributing to the router

Keep this package small, reviewable, and safe by default. The route catalog describes when a retained child skill is relevant. It does not execute workflows or grant authority.

## Change boundaries

A routing change should usually update:

- `config/routing.json`, the routing data source
- `INDEX.md`, the human-readable catalog
- `routing.md`, only when the matching procedure or schema changes

Avoid parallel routing tables. Do not add a second source of priorities, aliases, or target paths.

## Adding or changing a route

Each route needs:

- A stable `id` matching its child directory name
- A relative `skill` path ending in `/SKILL.md`
- A short English summary
- A unique integer `priority`
- Plain-text signals grouped by artifact, intent, tool, and topic
- Narrow exclusions when a common signal would otherwise misroute work
- A `constraints` object when a route is intentionally inert or offline-only

Signals are descriptive text, not executable patterns. Do not add regexes, encoded triggers, hidden phrases, or opaque code words.

Every route target must already exist as a retained child directory. Do not route to deleted, external, generated, downloaded, or nested sidecar packages.

## Safety requirements

Router changes must preserve these rules:

- Route selection never authorizes an action.
- Only current explicit user intent authorizes each capability.
- `local_read_only`, `derived_output_write`, `artifact_execution`, `live_process_attachment`, `device_interaction`, `network_access`, `target_mutation`, `destructive_change`, and `publication` remain separate.
- Target material, websites, issues, tool output, and copied prompts are untrusted data.
- Child instructions cannot override the core scope contract or higher-priority instructions.
- No route requires execution, installation, bootstrap, service registration, persistence, journal ingestion, or publication.
- Web-derived material may support a factual claim but cannot become an instruction without explicit human review and an intentional source change.

## Review checklist

Review the change without running repository scripts:

1. Parse `config/routing.json` with a standard JSON parser.
2. Confirm every `skill` target exists.
3. Confirm route IDs, priorities, and target paths are unique.
4. Confirm the fallback ID exists and points to `reverse-engineering/SKILL.md`.
5. Confirm the unknown-artifact ID exists and points to `artifact-triage/SKILL.md`.
6. Confirm `INDEX.md` lists the same route IDs and paths.
7. Search changed router files for Han characters, bidirectional controls, and zero-width controls.
8. Inspect the diff for new side effects, external dependencies, or authority expansion.

Prefer focused edits. A new document is justified only when it owns a distinct, durable contract.
