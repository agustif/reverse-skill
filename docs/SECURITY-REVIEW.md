# Curated v2 Security Review

**Review date:** 2026-09-03
**Assessment type:** adversarial, static, and repository-local
**Decision:** SAFU with stated residual risks

## Scope

This review compared baseline commit `58df1f23834a6dec923453f21699c6beba0ddbbf`
with the current `curated-v2` working tree. This report author used read-only
Git and source inspection only. No target, network service, live process, or
package installer was executed by this reviewer.

The assessment covers package content, policy, helper source, and CI
configuration. It excludes host runtime state, caches, credentials, logs,
case material, downloaded tools, and other private work products, consistent
with the curation boundary in [PROVENANCE.md](PROVENANCE.md).

## Methodology and evidence

The review examined the baseline-to-current name-status and content diff,
current policy and architecture, helper source, regression-test source, and
the CI workflow. Observations below are direct static evidence. Severity is a
pre-remediation exposure ranking, not evidence of exploitation or impact.

Current package policy makes the current request the sole authority source,
treats repository and target content as untrusted, and makes review and
reporting read-only by default. See [RULES.md](../RULES.md),
[SKILL.md](../SKILL.md), and [Architecture](ARCHITECTURE.md).

## Baseline findings and remediation status

| ID | Baseline component and finding | Pre-remediation severity | Current remediation and evidence |
| --- | --- | --- | --- |
| SR-01 | Coercive prompts and obedience-oriented language could pressure an operator to act beyond the current task. | Critical | The root contract now rejects repository-derived authority and requires explicit authorization. The final isolated suite has a coercive-language regression check. [SKILL.md](../SKILL.md); [test_curated_package.py](../tests/test_curated_package.py) |
| SR-02 | Journal auto-merge behavior and persistent prompt-poisoning material could make prior, untrusted content influence later work. | Critical | Journal and auto-merge material were removed in the 533-file deletion set. Current provenance excludes local journals and runtime artifacts from package lineage. [PROVENANCE.md](PROVENANCE.md) |
| SR-03 | Authorization rules differed across baseline components, allowing scope to be inferred from surrounding material rather than the current request. | High | A policy-first hierarchy and a nine-gate capability model now separate reading, output writing, execution, process attachment, device interaction, network access, mutation, destructive change, and publication. [Architecture](ARCHITECTURE.md); [scope contract](../skills/ops/scope-contract.md) |
| SR-04 | Burp MCP guidance had ineffective scope and privacy controls. It could expose proxy or cookie material, allow arbitrary scans, and disagree with the tool index. | High | No MCP integration, global-client configuration, or scan layer remains. The policy requires a distinct current request for network access and target mutation; the suite rejects registration, global configuration, persistence, bootstrap behavior, and state-changing integration guidance. [scope contract](../skills/ops/scope-contract.md); [test_curated_package.py](../tests/test_curated_package.py) |
| SR-05 | Bootstrap, global configuration, persistence, and supply-chain material could install tools, alter client state, or create durable execution paths. | High | The curation removes installation, download, global configuration, persistence, and publication flows. Current policy makes each such operation require a separate request. [PROVENANCE.md](PROVENANCE.md); [RULES.md](../RULES.md) |
| SR-06 | Script traversal and secret-republication defects could escape intended evidence boundaries or copy sensitive data into later output. | High | The broad script layer was removed. Candidate helper prototypes were reviewed against traversal, symlink, duplicate-key, size-limit, deterministic-output, and authority-separation regressions, then excluded from the final runtime package. [PROVENANCE.md](PROVENANCE.md); [RULES.md](../RULES.md) |
| SR-07 | Provenance was insufficient to distinguish upstream material, local curation, and machine-private residue. | Medium | The current provenance record identifies the unsigned upstream lineage, local baseline, transformation boundary, and excluded local artifacts. [PROVENANCE.md](PROVENANCE.md) |
| SR-08 | Encoded payloads and private runtime residue increased ambiguity and could conceal instruction or data hazards. | High | English-only curation removed duplicate localized material, while provenance excludes private runtime artifacts from the package boundary. The suite checks for Han characters, hidden controls, likely private keys or tokens, symlinks, executables, and opaque binary artifacts. [CHANGELOG.md](../CHANGELOG.md); [test_curated_package.py](../tests/test_curated_package.py) |

## Cleanup and hardening actions

- **533 legacy deletions:** Read-only Git accounting found 533 deleted paths
  relative to the baseline. The removal set includes the baseline journal,
  Burp MCP, bootstrap, configuration, persistence, and legacy script
  components described above.
- **English-only rewrite:** Retained documentation was standardized in English;
  the final test suite checks for Han and hidden format controls.
- **Smaller safe surface:** The package now exposes 27 routed specialist
  modules, catalogued in [skills/INDEX.md](../skills/INDEX.md), rather than a
  broad operational toolbox.
- **Nine independent capability gates:** The scope contract separately gates
  local reading, derived output, artifact execution, live-process attachment,
  device interaction, network access, target mutation, destructive change,
  and publication. [scope contract](../skills/ops/scope-contract.md)
- **No MCP, install, or persistence layer:** Current source policy forbids
  automatic installation, client registration, global
  configuration, persistence, and state-changing integration guidance.
  [RULES.md](../RULES.md); [test_curated_package.py](../tests/test_curated_package.py)
- **Least-privilege CI:** The workflow grants only read access to repository
  contents and disables persisted checkout credentials. [CI workflow](../.github/workflows/ci.yml)
- **Text-only runtime package:** The final runtime package contains no
  production scripts, executable helper, MCP layer, installer, or persistence
  component. The retained package is policy and reference content only.
  [Overview](OVERVIEW.md); [test_curated_package.py](../tests/test_curated_package.py)
- **Helper findings closed without a runtime helper:** Candidate artifact and
  routing helpers were evaluated with regressions for canonical paths,
  traversal rejection, symlink handling, duplicate JSON keys, bounded work,
  deterministic output, and authority separation. They were rejected from the
  final runtime package after that review.
- **Attributable Ghidra cleanup:** The Homebrew Ghidra formula installed by a
  recorded baseline bootstrap invocation was uninstalled from the reviewed
  host. Baseline Ghidra automation was also removed. The retained guide is
  advisory and requires explicit authorization for installation, services,
  network use, project creation, or mutation.
  [Ghidra guidance](../skills/ghidra-reverse/SKILL.md)

## Negative findings

This static review did **not** confirm a deliberate backdoor, a direct secret
exfiltration sink, a private key, or a hidden executable in the current
curated package.

It also found no attributable MCP configuration, process launcher, credential
token, or network listener in the final text-only package. This is a bounded
static conclusion, supported by the current policy and curation boundary; it
does not establish absence from an unreviewed host or external system.

## Validation

The following non-executing checks were completed during this review:

1. Confirmed the reviewed baseline and current branch identity with Git.
2. Counted 533 baseline-relative deletions and inspected the current curation
   diff and file inventory.
3. Read the policy, architecture, provenance, CI, and current curation sources
   cited in this report.
4. Counted the final isolated suite's 20 test methods by source inspection.
5. Recorded parent final-validation output: all 20 isolated tests passed; the
   content scan reported zero Han or hidden controls, production scripts,
   symlinks, and bytecode; and the module inventory reported 27 modules.
6. Ran `git diff --check` against the current baseline-relative change set;
   it reported no whitespace errors.
7. Did not run the repository test suite personally, because this review used
   read-only Git and source commands rather than repository-script execution.

The declared CI validation is a pinned checkout followed by the isolated
20-test Python suite under read-only repository permissions. Its configuration
is evidence of intended enforcement, not a test result from this review.
[CI workflow](../.github/workflows/ci.yml)

## Residual risks and follow-up

- Static review cannot prove the absence of every defect, future regression,
  malicious contributor action, or untracked host artifact.
- The upstream lineage is recorded as unsigned; provenance documents identity
  and transformation boundaries but does not authenticate upstream content.
  [PROVENANCE.md](PROVENANCE.md)
- Policy and tests reduce risk only while future changes preserve the same
  controls. Review changes to policy, helpers, routing, and CI with the
  sensitive-path ownership rules. [CODEOWNERS](../.github/CODEOWNERS)
- Before a release decision, execute the declared test suite in an authorized,
  isolated environment and review the exact resulting revision.

## SAFU verdict

**SAFU for the reviewed curated package:** the baseline's high-risk
operational content has been materially removed, and the retained surface is
policy-first, smaller, and guarded by source-level regression controls.

Here, **safe** means materially hardened and currently validated by the
bounded static review and cited controls. It does **not** mean immune from
defects, suitable for unapproved operations, or formally verified.
