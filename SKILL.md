---
name: reverse-skill
description: Route and execute authorized reverse engineering, binary analysis, protocol analysis, security assessment, CTF, and evidence-backed reporting workflows. Use when installing or invoking the complete reverse-skill package, especially when RULES.md, routing configuration, case initialization, tool inventory, formal reports, and field-journal continuity must remain available together.
---

# Reverse Skill Package Router

Treat this repository root as the installable skill boundary.

## Mandatory package integrity gate

Before routing or target interaction, verify these paths relative to this file:

- `RULES.md`
- `skills/SKILL.md`
- `skills/config/routing.json`
- `skills/scripts/master-route.sh`
- `skills/ops/scope-contract.md`

Stop if any path is missing. Report a partial installation and reinstall the repository root.

Do not continue from a standalone `skills/` subtree because it omits the authoritative root policy and package sidecars.

## Entry sequence

1. Read `RULES.md` completely.
2. Read `skills/SKILL.md` completely.
3. Run the platform router with the user request as the hint.
4. Create or resume the scoped case.
5. Open the selected primary skill and act only inside the recorded scope.
6. Close with Evidence, Findings, Paths, a report, and an anonymized field journal when required.

Use repository-relative paths throughout. Keep target artifacts outside this skill package.
