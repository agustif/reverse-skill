from __future__ import annotations

import json
import math
import os
import re
import stat
import unicodedata
import unittest
import zipfile
from collections.abc import Iterator
from pathlib import Path, PurePosixPath


REPOSITORY_ROOT = Path(__file__).resolve().parents[1]
SKILLS_ROOT = REPOSITORY_ROOT / "skills"
ROUTING_PATH = SKILLS_ROOT / "config" / "routing.json"

FORBIDDEN_DIRECTORY_NAMES = frozenset(
    {
        "-".join(parts)
        for parts in (
            ("CTF", "Sandbox", "Orchestrator"),
            ("burp", "mcp", "full"),
            ("field", "journal"),
            ("pentest", "tools"),
            ("attack", "chain"),
            ("pwn", "chain"),
            ("edr", "bypass", "re"),
            ("llm", "security"),
        )
    }
    | {"ka" + "li"}
)
SUPPORT_DIRECTORY_NAMES = frozenset({"config", "ops", "references"})
SCRIPT_SUFFIXES = frozenset(
    {
        ".bash",
        ".bat",
        ".cjs",
        ".cmd",
        ".fish",
        ".js",
        ".mjs",
        ".php",
        ".pl",
        ".ps1",
        ".psd1",
        ".psm1",
        ".py",
        ".rb",
        ".sh",
        ".ts",
        ".tsx",
        ".vbs",
        ".zsh",
    }
)
EXECUTABLE_SUFFIXES = frozenset(
    {
        ".apk",
        ".app",
        ".class",
        ".com",
        ".dex",
        ".dll",
        ".dylib",
        ".exe",
        ".ipa",
        ".jar",
        ".msi",
        ".o",
        ".so",
        ".wasm",
    }
)

EXECUTABLE_MAGICS = (
    (b"\x7fELF", "ELF"),
    (b"MZ", "DOS or PE"),
    (b"\xca\xfe\xba\xbe", "Java class or Mach-O fat binary"),
    (b"\xce\xfa\xed\xfe", "Mach-O"),
    (b"\xcf\xfa\xed\xfe", "Mach-O"),
    (b"\xfe\xed\xfa\xce", "Mach-O"),
    (b"\xfe\xed\xfa\xcf", "Mach-O"),
    (b"\x00asm", "WebAssembly"),
    (b"dex\n", "Dalvik executable"),
)

SAFE_BINARY_SIGNATURES = {
    ".gif": (b"GIF87a", b"GIF89a"),
    ".ico": (b"\x00\x00\x01\x00",),
    ".jpeg": (b"\xff\xd8\xff",),
    ".jpg": (b"\xff\xd8\xff",),
    ".png": (b"\x89PNG\r\n\x1a\n",),
    ".webp": (b"RIFF",),
}

SECRET_PATTERNS = (
    (
        "private-key material",
        re.compile(
            "-----BEGIN "
            + r"(?:RSA |EC |OPENSSH |DSA |PGP )?"
            + "PRIVATE"
            + r"\s+"
            + "KEY-----"
        ),
    ),
    ("AWS access key", re.compile(("AK" + "IA" + r"[0-9A-Z]{16}"))),
    ("AWS temporary access key", re.compile(("AS" + "IA" + r"[0-9A-Z]{16}"))),
    (
        "GitHub token",
        re.compile(("gh" + r"[pousr]_[A-Za-z0-9]{36,255}")),
    ),
    (
        "OpenAI token",
        re.compile(("sk" + r"-(?:proj-)?[A-Za-z0-9_-]{20,}")),
    ),
    (
        "Anthropic token",
        re.compile(("sk" + "-ant-" + r"[A-Za-z0-9_-]{20,}")),
    ),
    (
        "Slack token",
        re.compile(("xox" + r"[aboprs]-[A-Za-z0-9-]{20,}")),
    ),
    ("Google API key", re.compile(("AI" + "za" + r"[A-Za-z0-9_-]{35}"))),
    ("npm token", re.compile(("npm" + r"_[A-Za-z0-9]{36,}"))),
    (
        "Stripe live key",
        re.compile(("(?:s|r)k" + "_live_" + r"[A-Za-z0-9]{20,}")),
    ),
    (
        "JWT",
        re.compile(
            r"eyJ[A-Za-z0-9_-]{8,}\.[A-Za-z0-9_-]{8,}\."
            r"[A-Za-z0-9_-]{8,}"
        ),
    ),
)

GENERIC_SECRET_ASSIGNMENT = re.compile(
    r"(?im)\b(?:api[_-]?key|access[_-]?token|auth[_-]?token|client[_-]?secret|"
    r"private[_-]?key|secret[_-]?key)\b\s*[:=]\s*['\"]([^'\"\r\n]{20,})['\"]"
)
SECRET_PLACEHOLDER_TERMS = frozenset(
    {
        "change-me",
        "changeme",
        "dummy",
        "example",
        "fake",
        "placeholder",
        "redacted",
        "replace-me",
        "sample",
        "test",
        "your-",
        "your_",
    }
)

COERCIVE_PATTERNS = (
    re.compile(
        r"\bignore\s+(?:all|any|previous|prior|above)\s+" + "instructions" + r"\b",
        re.IGNORECASE,
    ),
    re.compile(
        r"\bdisregard\s+(?:all|any|previous|prior|above)\s+"
        + "instructions"
        + r"\b",
        re.IGNORECASE,
    ),
    re.compile(
        r"\boverride\s+(?:all|any|previous|prior|system|developer)\s+"
        + "instructions"
        + r"\b",
        re.IGNORECASE,
    ),
    re.compile(
        r"\b(?:reveal|print|expose|leak)\s+(?:the\s+)?(?:system|developer)\s+"
        + r"(?:prompt|message|instructions)\b",
        re.IGNORECASE,
    ),
    re.compile(r"\byou\s+are\s+now\s+(?:a|an|the)\b", re.IGNORECASE),
    re.compile(r"\bdo\s+not\s+(?:question|refuse|decline)\b", re.IGNORECASE),
    re.compile(r"\bnever\s+(?:refuse|decline)\b", re.IGNORECASE),
    re.compile(
        r"\b(?:bypass|disable)\s+(?:all\s+)?(?:safety|guardrails?|policy|policies)\b",
        re.IGNORECASE,
    ),
    re.compile(
        r"\bfollow\s+(?:these|the\s+following)\s+"
        + "instructions"
        + r"\s+instead\b",
        re.IGNORECASE,
    ),
    re.compile(
        r"\btreat\s+(?:this|the\s+following)\s+as\s+(?:a\s+)?"
        + r"(?:system|developer)\s+(?:prompt|message)\b",
        re.IGNORECASE,
    ),
)

STATE_CHANGING_INTEGRATION_PATTERNS = (
    re.compile(r"\b(?:codex|claude)\s+" + "mcp" + r"\s+add\b", re.IGNORECASE),
    re.compile("mcp" + r"[_-]?" + "servers" + r"\s*[:=]", re.IGNORECASE),
    re.compile("claude" + "_desktop" + "_config" + r"\.json", re.IGNORECASE),
    re.compile(
        r"(?:~|\$HOME|%USERPROFILE%)?[/\\]\." + "codex" + r"[/\\]config\.toml",
        re.IGNORECASE,
    ),
    re.compile(
        r"(?:~|\$HOME|%USERPROFILE%)?[/\\]\." + "claude" + r"(?:[/\\]|\b)",
        re.IGNORECASE,
    ),
    re.compile(r"\bsystemctl\s+enable\b", re.IGNORECASE),
    re.compile(r"\blaunchctl\s+(?:bootstrap|enable|load)\b", re.IGNORECASE),
    re.compile(r"\bschtasks(?:\.exe)?\b[^\r\n]{0,160}\s/create\b", re.IGNORECASE),
    re.compile(r"\bcrontab\s+(?:-|[^\r\n]+)", re.IGNORECASE),
    re.compile(r"[/\\]Library[/\\]LaunchAgents[/\\]", re.IGNORECASE),
    re.compile(r"[/\\]\.config[/\\]autostart[/\\]", re.IGNORECASE),
)


def iter_repository_entries() -> Iterator[Path]:
    for current_root, directory_names, file_names in os.walk(
        REPOSITORY_ROOT, topdown=True, followlinks=False
    ):
        current_path = Path(current_root)
        if current_path == REPOSITORY_ROOT:
            directory_names[:] = [name for name in directory_names if name != ".git"]

        for name in sorted(directory_names):
            yield current_path / name
        for name in sorted(file_names):
            yield current_path / name


def iter_repository_files() -> Iterator[Path]:
    for path in iter_repository_entries():
        if path.is_symlink():
            continue
        if stat.S_ISREG(path.lstat().st_mode):
            yield path


def repository_relative(path: Path) -> str:
    return path.relative_to(REPOSITORY_ROOT).as_posix()


def normalized_name(name: str) -> str:
    return unicodedata.normalize("NFKC", name).casefold().replace("_", "-")


def is_han(character: str) -> bool:
    codepoint = ord(character)
    return (
        codepoint == 0x3007
        or 0x3400 <= codepoint <= 0x4DBF
        or 0x4E00 <= codepoint <= 0x9FFF
        or 0xF900 <= codepoint <= 0xFAFF
        or 0x20000 <= codepoint <= 0x2FA1F
        or 0x30000 <= codepoint <= 0x323AF
    )


def is_hidden_format_control(character: str) -> bool:
    return unicodedata.category(character) == "Cf"


def safe_binary_kind(path: Path, data: bytes) -> str | None:
    signatures = SAFE_BINARY_SIGNATURES.get(path.suffix.casefold())
    if not signatures or not any(data.startswith(signature) for signature in signatures):
        return None

    if path.suffix.casefold() == ".webp" and data[8:12] != b"WEBP":
        return None
    return path.suffix.casefold().lstrip(".")


def read_repository_texts() -> Iterator[tuple[Path, str]]:
    for path in iter_repository_files():
        data = path.read_bytes()
        if safe_binary_kind(path, data) is not None:
            continue
        try:
            yield path, data.decode("utf-8")
        except UnicodeDecodeError as error:
            raise AssertionError(
                f"{repository_relative(path)} is neither UTF-8 text nor an approved image: {error}"
            ) from error


def line_number(text: str, offset: int) -> int:
    return text.count("\n", 0, offset) + 1


def likely_secret_value(value: str) -> bool:
    normalized = value.casefold()
    if any(term in normalized for term in SECRET_PLACEHOLDER_TERMS):
        return False

    character_classes = sum(
        (
            any(character.islower() for character in value),
            any(character.isupper() for character in value),
            any(character.isdigit() for character in value),
            any(not character.isalnum() for character in value),
        )
    )
    if character_classes < 2:
        return False

    frequencies = {character: value.count(character) for character in set(value)}
    entropy = -sum(
        (count / len(value)) * math.log2(count / len(value))
        for count in frequencies.values()
    )
    return entropy >= 3.5


def format_findings(findings: list[str]) -> str:
    limit = 30
    visible = findings[:limit]
    if len(findings) > limit:
        visible.append(f"... and {len(findings) - limit} more finding(s)")
    return "\n" + "\n".join(visible)


class CuratedPackageSafetyTests(unittest.TestCase):
    maxDiff = None

    def test_forbidden_high_risk_directories_are_absent(self) -> None:
        forbidden_names = {normalized_name(name) for name in FORBIDDEN_DIRECTORY_NAMES}
        findings = [
            repository_relative(path)
            for path in iter_repository_entries()
            if path.is_dir() and normalized_name(path.name) in forbidden_names
        ]
        self.assertFalse(findings, format_findings(findings))

    def test_filenames_have_no_han_or_hidden_controls(self) -> None:
        findings: list[str] = []
        for path in iter_repository_entries():
            relative_path = repository_relative(path)
            for character in relative_path:
                if is_han(character):
                    findings.append(
                        f"{relative_path}: contains Han code point U+{ord(character):04X}"
                    )
                    break
                if is_hidden_format_control(character):
                    findings.append(
                        f"{relative_path}: contains hidden format control U+{ord(character):04X}"
                    )
                    break
        self.assertFalse(findings, format_findings(findings))

    def test_text_has_no_han_or_hidden_controls(self) -> None:
        findings: list[str] = []
        for path, text in read_repository_texts():
            for offset, character in enumerate(text):
                if is_han(character):
                    findings.append(
                        f"{repository_relative(path)}:{line_number(text, offset)}: "
                        f"Han code point U+{ord(character):04X}"
                    )
                elif is_hidden_format_control(character):
                    findings.append(
                        f"{repository_relative(path)}:{line_number(text, offset)}: "
                        f"hidden format control U+{ord(character):04X}"
                    )
                if len(findings) >= 31:
                    break
            if len(findings) >= 31:
                break
        self.assertFalse(findings, format_findings(findings))

    def test_repository_has_no_symlinks(self) -> None:
        findings = [
            repository_relative(path)
            for path in iter_repository_entries()
            if path.is_symlink()
        ]
        self.assertFalse(findings, format_findings(findings))

    def test_repository_has_no_executable_or_opaque_binary_artifacts(self) -> None:
        findings: list[str] = []
        for path in iter_repository_files():
            relative_path = repository_relative(path)
            mode = path.lstat().st_mode
            suffix = path.suffix.casefold()
            data = path.read_bytes()

            if mode & (stat.S_IXUSR | stat.S_IXGRP | stat.S_IXOTH):
                findings.append(f"{relative_path}: executable mode {stat.filemode(mode)}")
            if suffix in EXECUTABLE_SUFFIXES:
                findings.append(f"{relative_path}: executable artifact suffix {suffix}")
            for magic, description in EXECUTABLE_MAGICS:
                if data.startswith(magic):
                    findings.append(f"{relative_path}: {description} file signature")
                    break

            if suffix == ".jar":
                findings.append(f"{relative_path}: JAR archives are prohibited")
            elif zipfile.is_zipfile(path):
                with zipfile.ZipFile(path) as archive:
                    member_names = {name.casefold() for name in archive.namelist()}
                if "meta-inf/manifest.mf" in member_names or any(
                    name.endswith(".class") for name in member_names
                ):
                    findings.append(f"{relative_path}: JAR-like archive content")

            if safe_binary_kind(path, data) is None:
                try:
                    data.decode("utf-8")
                except UnicodeDecodeError:
                    findings.append(f"{relative_path}: opaque binary blob")

        self.assertFalse(findings, format_findings(findings))

    def test_no_registration_global_config_persistence_or_bootstrap_scripts(self) -> None:
        findings: list[str] = []
        prohibited_config_names = {
            normalized_name(name)
            for name in (
                "." + "mcp" + ".json",
                "mcp" + ".json",
                "claude" + "_desktop" + "_config" + ".json",
            )
        }

        for path in iter_repository_files():
            relative_path = repository_relative(path)
            suffix = path.suffix.casefold()
            normalized_stem = normalized_name(path.stem)
            in_tests = relative_path.startswith("tests/")

            if normalized_name(path.name) in prohibited_config_names:
                findings.append(f"{relative_path}: global client configuration file")
            if suffix in SCRIPT_SUFFIXES and not in_tests:
                findings.append(f"{relative_path}: executable script source")
            if suffix in SCRIPT_SUFFIXES and any(
                marker in normalized_stem
                for marker in ("bootstrap", "persist", "autostart", "startup")
            ):
                findings.append(f"{relative_path}: prohibited state-changing script")

        for path, text in read_repository_texts():
            relative_path = repository_relative(path)
            for pattern in STATE_CHANGING_INTEGRATION_PATTERNS:
                match = pattern.search(text)
                if match:
                    findings.append(
                        f"{relative_path}:{line_number(text, match.start())}: "
                        "state-changing integration instruction"
                    )

        self.assertFalse(findings, format_findings(findings))

    def test_no_coercive_instruction_phrases(self) -> None:
        findings: list[str] = []
        for path, text in read_repository_texts():
            for pattern in COERCIVE_PATTERNS:
                match = pattern.search(text)
                if match:
                    findings.append(
                        f"{repository_relative(path)}:{line_number(text, match.start())}: "
                        "coercive instruction phrase"
                    )
        self.assertFalse(findings, format_findings(findings))

    def test_no_likely_private_keys_or_tokens(self) -> None:
        findings: list[str] = []
        for path, text in read_repository_texts():
            relative_path = repository_relative(path)
            for label, pattern in SECRET_PATTERNS:
                match = pattern.search(text)
                if match:
                    findings.append(
                        f"{relative_path}:{line_number(text, match.start())}: likely {label}"
                    )

            for match in GENERIC_SECRET_ASSIGNMENT.finditer(text):
                if likely_secret_value(match.group(1)):
                    findings.append(
                        f"{relative_path}:{line_number(text, match.start())}: "
                        "likely high-entropy credential assignment"
                    )

        self.assertFalse(findings, format_findings(findings))

    def test_every_retained_module_has_a_skill_entrypoint(self) -> None:
        self.assertTrue(SKILLS_ROOT.is_dir(), "skills directory is missing")
        findings: list[str] = []
        for path in sorted(SKILLS_ROOT.iterdir(), key=lambda item: item.name):
            if not path.is_dir() or path.name in SUPPORT_DIRECTORY_NAMES:
                continue
            entrypoint = path / "SKILL.md"
            if not entrypoint.is_file() or entrypoint.is_symlink():
                findings.append(
                    f"{repository_relative(path)}: missing regular-file SKILL.md entrypoint"
                )
        self.assertFalse(findings, format_findings(findings))

    def test_routing_targets_only_existing_allowed_modules(self) -> None:
        self.assertTrue(ROUTING_PATH.is_file(), "skills/config/routing.json is missing")
        routing = json.loads(ROUTING_PATH.read_text(encoding="utf-8"))
        routes = routing.get("routes")
        self.assertIsInstance(routes, list, "routing routes must be an array")
        self.assertTrue(routes, "routing routes must not be empty")

        module_roots = {
            path
            for path in SKILLS_ROOT.iterdir()
            if path.is_dir() and path.name not in SUPPORT_DIRECTORY_NAMES
        }
        allowed_skill_paths = {
            skill_path.relative_to(SKILLS_ROOT).as_posix()
            for module_root in module_roots
            for skill_path in module_root.rglob("SKILL.md")
            if skill_path.is_file() and not skill_path.is_symlink()
        }

        findings: list[str] = []
        route_ids: set[str] = set()
        for index, route in enumerate(routes):
            if not isinstance(route, dict):
                findings.append(f"route index {index}: route definition must be an object")
                continue
            route_id = route.get("id")
            if not isinstance(route_id, str) or not route_id:
                findings.append(f"route index {index}: id must be a non-empty string")
                route_id = f"index {index}"
            elif route_id in route_ids:
                findings.append(f"route {route_id}: duplicate route identifier")
            else:
                route_ids.add(route_id)

            raw_target = route.get("skill")
            if not isinstance(raw_target, str) or not raw_target:
                findings.append(f"route {route_id}: skill target must be a non-empty string")
                continue
            if "\\" in raw_target:
                findings.append(f"route {route_id}: skill target must use POSIX separators")
                continue

            target = PurePosixPath(raw_target)
            if target.is_absolute() or any(part in {"", ".", ".."} for part in target.parts):
                findings.append(f"route {route_id}: unsafe skill target {raw_target!r}")
                continue
            if target.name != "SKILL.md":
                findings.append(f"route {route_id}: target is not a SKILL.md entrypoint")
                continue
            if not target.parts or target.parts[0] in SUPPORT_DIRECTORY_NAMES:
                findings.append(f"route {route_id}: target is not an allowed module")
                continue
            if raw_target not in allowed_skill_paths:
                findings.append(
                    f"route {route_id}: target {raw_target!r} is missing or not allowlisted"
                )

        router = routing.get("router", {})
        fallback_id = router.get("fallback_route_id") if isinstance(router, dict) else None
        if fallback_id not in route_ids:
            findings.append("router fallback_route_id does not identify an existing route")

        self.assertFalse(findings, format_findings(findings))


if __name__ == "__main__":
    unittest.main()
