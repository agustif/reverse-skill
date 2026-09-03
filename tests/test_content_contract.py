from __future__ import annotations

import re
import unittest
from pathlib import Path

from repository_validation import (
    REPOSITORY_ROOT,
    extract_markdown_links,
    internal_code_path_candidates,
    iter_repository_files,
    load_json_strict,
    markdown_anchors,
    parse_skill_frontmatter,
    path_has_exact_case,
    repository_relative,
    resolve_relative_link,
)


def dashed(*parts: str) -> str:
    return "-".join(parts)


REMOVED_PATH_PREFIXES = frozenset(
    {
        dashed("CTF", "Sandbox", "Orchestrator") + "/",
        dashed("api", "security") + "/",
        dashed("attack", "chain") + "/",
        dashed("browser", "automation") + "/",
        dashed("burp", "mcp", "full") + "/",
        dashed("cloud", "k8s") + "/",
        dashed("ctf", "sandbox") + "/",
        dashed("database", "security") + "/",
        dashed("dsl", "vm", "reverse") + "/",
        dashed("edr", "bypass", "re") + "/",
        dashed("email", "security") + "/",
        dashed("field", "journal") + "/",
        dashed("firmware", "pentest") + "/",
        dashed("identity", "federation") + "/",
        dashed("llm", "security") + "/",
        dashed("ot", "ics") + "/",
        dashed("patch", "diff", "exploit") + "/",
        dashed("pentest", "tools") + "/",
        dashed("pwn", "chain") + "/",
        dashed("radio", "sdr") + "/",
        dashed("wifi", "wireless") + "/",
        dashed("windows", "ad") + "/",
        ("ka" + "li") + "/",
        ("scr" + "ipts") + "/",
    }
)
REMOVED_FILE_NAMES = frozenset(
    {
        "README" + "-kali.md",
        "README" + "_zh.md",
        "RULES" + "_zh.md",
        "routing" + "_zh.md",
        "reverse" + "-skill.png",
    }
)


def finding_summary(findings: list[str]) -> str:
    limit = 30
    visible = findings[:limit]
    if len(findings) > limit:
        visible.append(f"... and {len(findings) - limit} more finding(s)")
    return "\n" + "\n".join(visible)


class ContentContractTests(unittest.TestCase):
    maxDiff = None

    def test_json_files_have_no_duplicate_object_keys(self) -> None:
        findings: list[str] = []
        for path in iter_repository_files():
            if path.suffix.casefold() != ".json":
                continue
            try:
                load_json_strict(path)
            except (ValueError, UnicodeDecodeError) as error:
                findings.append(f"{repository_relative(path)}: {error}")
        self.assertFalse(findings, finding_summary(findings))

    def test_skill_frontmatter_has_exact_required_fields(self) -> None:
        findings: list[str] = []
        for path in iter_repository_files():
            if path.name != "SKILL.md":
                continue
            try:
                frontmatter = parse_skill_frontmatter(path)
            except ValueError as error:
                findings.append(str(error))
                continue

            if path.parent.parent.name == "skills" and frontmatter.name != path.parent.name:
                findings.append(
                    f"{repository_relative(path)}: frontmatter name {frontmatter.name!r} "
                    f"does not match module directory {path.parent.name!r}"
                )
        self.assertFalse(findings, finding_summary(findings))

    def test_skill_files_do_not_exceed_500_lines(self) -> None:
        findings: list[str] = []
        for path in iter_repository_files():
            if path.name != "SKILL.md":
                continue
            line_count = len(path.read_text(encoding="utf-8").splitlines())
            if line_count > 500:
                findings.append(f"{repository_relative(path)}: {line_count} lines")
        self.assertFalse(findings, finding_summary(findings))

    def test_all_relative_markdown_links_resolve(self) -> None:
        findings: list[str] = []
        anchor_cache: dict[Path, set[str]] = {}
        for source in iter_repository_files():
            if source.suffix.casefold() != ".md":
                continue
            text = source.read_text(encoding="utf-8")
            for link in extract_markdown_links(text):
                try:
                    resolution = resolve_relative_link(source, link.destination)
                except ValueError as error:
                    findings.append(f"{repository_relative(source)}:{link.line}: {error}")
                    continue
                if resolution is None:
                    continue
                target, fragment = resolution
                if not target.exists() or not path_has_exact_case(target):
                    findings.append(
                        f"{repository_relative(source)}:{link.line}: missing relative link "
                        f"target {link.destination!r}"
                    )
                    continue
                if fragment and target.is_file() and target.suffix.casefold() == ".md":
                    anchors = anchor_cache.setdefault(target, markdown_anchors(target))
                    if fragment not in anchors:
                        findings.append(
                            f"{repository_relative(source)}:{link.line}: missing anchor "
                            f"{fragment!r} in {repository_relative(target)}"
                        )
        self.assertFalse(findings, finding_summary(findings))

    def test_code_spans_do_not_reference_missing_internal_paths(self) -> None:
        findings: list[str] = []
        for source in iter_repository_files():
            if source.suffix.casefold() != ".md":
                continue
            text = source.read_text(encoding="utf-8")
            for candidate, line in internal_code_path_candidates(text):
                local_target = (source.parent / candidate).resolve()
                root_target = (REPOSITORY_ROOT / candidate).resolve()
                if not any(
                    target.exists() and path_has_exact_case(target)
                    for target in (local_target, root_target)
                    if target.is_relative_to(REPOSITORY_ROOT.resolve())
                ):
                    findings.append(
                        f"{repository_relative(source)}:{line}: stale internal path {candidate!r}"
                    )
        self.assertFalse(findings, finding_summary(findings))

    def test_text_does_not_reference_removed_paths(self) -> None:
        removed_names = sorted(REMOVED_PATH_PREFIXES | REMOVED_FILE_NAMES, key=len, reverse=True)
        patterns = {
            name: re.compile(
                r"(?<![A-Za-z0-9_-])" + re.escape(name),
                re.IGNORECASE,
            )
            for name in removed_names
        }
        findings: list[str] = []
        for path in iter_repository_files():
            try:
                text = path.read_text(encoding="utf-8")
            except UnicodeDecodeError:
                continue
            for name, pattern in patterns.items():
                match = pattern.search(text)
                if match:
                    line = text.count("\n", 0, match.start()) + 1
                    findings.append(
                        f"{repository_relative(path)}:{line}: references removed path {name!r}"
                    )
        self.assertFalse(findings, finding_summary(findings))

    def test_codeowners_covers_sensitive_paths(self) -> None:
        codeowners_path = REPOSITORY_ROOT / ".github" / "CODEOWNERS"
        self.assertTrue(codeowners_path.is_file(), ".github/CODEOWNERS is missing")
        ownership: dict[str, list[str]] = {}
        for line_number, line in enumerate(
            codeowners_path.read_text(encoding="utf-8").splitlines(), start=1
        ):
            stripped = line.strip()
            if not stripped or stripped.startswith("#"):
                continue
            fields = stripped.split()
            self.assertGreaterEqual(
                len(fields), 2, f".github/CODEOWNERS:{line_number}: owner is missing"
            )
            ownership[fields[0]] = fields[1:]

        expected_patterns = {
            "*",
            "/SKILL.md",
            "/RULES.md",
            "/AGENTS.md",
            "/skills/SKILL.md",
            "/skills/config/routing.json",
            "/skills/ops/**",
            "/tests/**",
            "/.github/workflows/**",
        }
        self.assertTrue(expected_patterns.issubset(ownership))
        for pattern in expected_patterns:
            self.assertIn("@agustif", ownership[pattern])

if __name__ == "__main__":
    unittest.main()
