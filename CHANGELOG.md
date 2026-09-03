# Changelog

All notable changes to this fork are documented here.

## 2.0.0 - 2026-09-03

### Safety

- Made system, developer, and current user policy explicitly controlling.
- Classified repository content, target data, and tool output as untrusted.
- Made review, audit, planning, and reporting workflows read-only.
- Required current-task authorization for every scoped operation.
- Gated installs, downloads, network access, configuration, persistence, publication, and target mutation.
- Removed self-starting setup, download, routing, and configuration behavior.
- Removed language that treated side effects as proof of completion.
- Added evidence, redaction, uncertainty, and stop-condition rules.
- Removed MCP integrations, automatic installers, global configuration writers, hidden persistence, journal auto-merge, and offensive payload corpora.
- Removed all production script sources from the runtime skill package.

### Curation

- Reduced the root skill contract to a concise, consent-first workflow.
- Removed duplicate Chinese documentation.
- Removed sponsor and promotional assets.
- Removed obsolete release, review, audit, and platform-detail documents.
- Standardized retained documentation in English.
- Reduced the baseline by 533 paths and rewrote the retained modules around offline, read-only analysis.
- Retained 27 routed specialist modules and added focused artifact-triage, firmware-reverse, and managed-code workflows.
- Added nine independent capability gates covering reads, derived writes, execution, process attachment, device interaction, network use, mutation, destruction, and publication.

### Validation

- Added least-privilege CI with pinned checkout code and no dependency installation.
- Added repository-only tests for frontmatter, links, routing, Unicode controls, secrets, forbidden operational surfaces, symlinks, executables, and binary artifacts.
- Added CODEOWNERS protection for policy, routing, operations contracts, tests, and workflows.
- Added an adversarial security review with a bounded SAFU verdict and residual-risk statement.

### Provenance

- Added a centralized [provenance record](docs/PROVENANCE.md) for source lineage, transformation boundaries, and excluded local artifacts.
- Preserved the upstream MIT License and copyright attribution.
