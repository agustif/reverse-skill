from __future__ import annotations

import json
import re
import unicodedata
from collections.abc import Iterator
from dataclasses import dataclass
from pathlib import Path
from urllib.parse import unquote, urlsplit


REPOSITORY_ROOT = Path(__file__).resolve().parents[1]
SKILLS_ROOT = REPOSITORY_ROOT / "skills"
ROUTING_PATH = SKILLS_ROOT / "config" / "routing.json"
ROUTING_CASES_PATH = Path(__file__).with_name("routing_cases.json")

FRONTMATTER_FIELD_PATTERN = re.compile(r"^([A-Za-z][A-Za-z0-9_-]*):\s*(.*)$")
INLINE_LINK_PATTERN = re.compile(
    r"!?\[[^\]\r\n]*\]\(\s*(?P<target><[^>\r\n]+>|[^\s)\r\n]+)"
    r"(?:\s+(?:\"[^\"\r\n]*\"|'[^'\r\n]*'|\([^()\r\n]*\)))?\s*\)"
)
REFERENCE_LINK_PATTERN = re.compile(
    r"(?m)^\s{0,3}\[[^\]\r\n]+\]:\s*(?P<target><[^>\r\n]+>|\S+)"
)
ATX_HEADING_PATTERN = re.compile(r"(?m)^\s{0,3}#{1,6}\s+(.+?)\s*#*\s*$")
HTML_ANCHOR_PATTERN = re.compile(
    r"<a\s+(?:[^>]*?\s+)?(?:id|name)=[\"']([^\"']+)[\"'][^>]*>",
    re.IGNORECASE,
)
CODE_SPAN_PATTERN = re.compile(r"`([^`\r\n]+)`")
INTERNAL_PATH_SUFFIXES = frozenset(
    {".json", ".md", ".png", ".ps1", ".py", ".sh", ".yaml", ".yml"}
)


class DuplicateJsonKeyError(ValueError):
    pass


@dataclass(frozen=True)
class Frontmatter:
    name: str
    description: str
    closing_line: int


@dataclass(frozen=True)
class MarkdownLink:
    destination: str
    line: int


def repository_relative(path: Path) -> str:
    return path.relative_to(REPOSITORY_ROOT).as_posix()


def iter_repository_files() -> Iterator[Path]:
    for path in sorted(REPOSITORY_ROOT.rglob("*")):
        if ".git" in path.parts or path.is_symlink() or not path.is_file():
            continue
        yield path


def _reject_duplicate_keys(pairs: list[tuple[str, object]]) -> dict[str, object]:
    result: dict[str, object] = {}
    for key, value in pairs:
        if key in result:
            raise DuplicateJsonKeyError(f"duplicate object key {key!r}")
        result[key] = value
    return result


def load_json_strict(path: Path) -> object:
    return json.loads(
        path.read_text(encoding="utf-8"),
        object_pairs_hook=_reject_duplicate_keys,
    )


def _parse_frontmatter_scalar(path: Path, line: int, raw_value: str) -> str:
    value = raw_value.strip()
    if not value:
        raise ValueError(f"{repository_relative(path)}:{line}: empty frontmatter value")

    if value.startswith('"'):
        try:
            decoded = json.loads(value)
        except json.JSONDecodeError as error:
            raise ValueError(
                f"{repository_relative(path)}:{line}: invalid quoted frontmatter scalar"
            ) from error
        if not isinstance(decoded, str):
            raise ValueError(
                f"{repository_relative(path)}:{line}: frontmatter value must be a string"
            )
        return decoded

    if value.startswith("'"):
        if len(value) < 2 or not value.endswith("'"):
            raise ValueError(
                f"{repository_relative(path)}:{line}: invalid quoted frontmatter scalar"
            )
        return value[1:-1].replace("''", "'")

    if value[0] in "[{|>&*!":
        raise ValueError(
            f"{repository_relative(path)}:{line}: frontmatter value must be a scalar string"
        )
    return value


def parse_skill_frontmatter(path: Path) -> Frontmatter:
    lines = path.read_text(encoding="utf-8").splitlines()
    if not lines or lines[0] != "---":
        raise ValueError(f"{repository_relative(path)}:1: missing opening frontmatter delimiter")

    try:
        closing_index = lines.index("---", 1)
    except ValueError as error:
        raise ValueError(
            f"{repository_relative(path)}: missing closing frontmatter delimiter"
        ) from error

    fields: dict[str, str] = {}
    frontmatter_lines = lines[1:closing_index]
    offset = 0
    while offset < len(frontmatter_lines):
        line_index = offset + 2
        line = frontmatter_lines[offset]
        if not line:
            offset += 1
            continue
        match = FRONTMATTER_FIELD_PATTERN.fullmatch(line)
        if not match:
            raise ValueError(
                f"{repository_relative(path)}:{line_index}: unsupported frontmatter syntax"
            )
        key, raw_value = match.groups()
        if key in fields:
            raise ValueError(
                f"{repository_relative(path)}:{line_index}: duplicate frontmatter field {key!r}"
            )
        block_style = raw_value.strip()
        if block_style in {">", ">-", ">+", "|", "|-", "|+"}:
            block_lines: list[str] = []
            offset += 1
            while offset < len(frontmatter_lines):
                block_line = frontmatter_lines[offset]
                if block_line and not block_line[0].isspace():
                    break
                block_lines.append(block_line.strip())
                offset += 1
            if not block_lines or not any(block_lines):
                raise ValueError(
                    f"{repository_relative(path)}:{line_index}: empty block frontmatter value"
                )
            separator = " " if block_style.startswith(">") else "\n"
            fields[key] = separator.join(block_lines).strip()
            continue

        fields[key] = _parse_frontmatter_scalar(path, line_index, raw_value)
        offset += 1

    expected_fields = {"name", "description"}
    if set(fields) != expected_fields:
        raise ValueError(
            f"{repository_relative(path)}: frontmatter fields must be exactly "
            f"{sorted(expected_fields)!r}; found {sorted(fields)!r}"
        )
    if not fields["name"].strip() or not fields["description"].strip():
        raise ValueError(f"{repository_relative(path)}: frontmatter values must not be blank")
    if "todo" in fields["description"].casefold():
        raise ValueError(f"{repository_relative(path)}: description contains a placeholder")

    return Frontmatter(
        name=fields["name"],
        description=fields["description"],
        closing_line=closing_index + 1,
    )


def extract_markdown_links(text: str) -> Iterator[MarkdownLink]:
    matches = list(INLINE_LINK_PATTERN.finditer(text))
    matches.extend(REFERENCE_LINK_PATTERN.finditer(text))
    for match in sorted(matches, key=lambda item: item.start()):
        destination = match.group("target")
        if destination.startswith("<") and destination.endswith(">"):
            destination = destination[1:-1]
        yield MarkdownLink(
            destination=destination,
            line=text.count("\n", 0, match.start()) + 1,
        )


def _github_heading_slug(heading: str) -> str:
    heading = re.sub(r"<[^>]+>", "", heading)
    heading = re.sub(r"!?\[([^\]]+)\]\([^)]*\)", r"\1", heading)
    heading = re.sub(r"[`*_~]", "", heading)
    normalized = unicodedata.normalize("NFKC", heading).casefold().strip()
    normalized = "".join(
        character
        for character in normalized
        if character in {"-", "_", " "}
        or character.isalnum()
        or unicodedata.category(character).startswith("L")
    )
    return re.sub(r"\s+", "-", normalized)


def markdown_anchors(path: Path) -> set[str]:
    text = path.read_text(encoding="utf-8")
    anchors = set(HTML_ANCHOR_PATTERN.findall(text))
    seen_slugs: dict[str, int] = {}
    for heading in ATX_HEADING_PATTERN.findall(text):
        base_slug = _github_heading_slug(heading)
        duplicate_number = seen_slugs.get(base_slug, 0)
        slug = base_slug if duplicate_number == 0 else f"{base_slug}-{duplicate_number}"
        seen_slugs[base_slug] = duplicate_number + 1
        anchors.add(slug)
    return anchors


def resolve_relative_link(source: Path, destination: str) -> tuple[Path, str] | None:
    parsed = urlsplit(destination)
    if parsed.scheme or parsed.netloc or destination.startswith(("/", "//")):
        return None

    relative_target = unquote(parsed.path).replace("\\ ", " ")
    target = source if not relative_target else source.parent / relative_target
    resolved = target.resolve()
    try:
        resolved.relative_to(REPOSITORY_ROOT.resolve())
    except ValueError as error:
        raise ValueError("relative link escapes the repository") from error
    return resolved, unquote(parsed.fragment)


def path_has_exact_case(path: Path) -> bool:
    try:
        relative_parts = path.relative_to(REPOSITORY_ROOT.resolve()).parts
    except ValueError:
        return False

    current = REPOSITORY_ROOT.resolve()
    for part in relative_parts:
        exact_child = next((child for child in current.iterdir() if child.name == part), None)
        if exact_child is None:
            return False
        current = exact_child
    return True


def internal_code_path_candidates(text: str) -> Iterator[tuple[str, int]]:
    for match in CODE_SPAN_PATTERN.finditer(text):
        value = match.group(1).strip()
        if not value or value.startswith(("/", "<")):
            continue
        if any(character.isspace() for character in value):
            continue
        parsed = urlsplit(value)
        if parsed.scheme or parsed.netloc or any(marker in value for marker in ("*", "{", "}")):
            continue
        candidate = unquote(parsed.path)
        if not candidate:
            continue
        if "/" not in candidate and Path(candidate).suffix.casefold() not in INTERNAL_PATH_SUFFIXES:
            continue
        yield candidate, text.count("\n", 0, match.start()) + 1
