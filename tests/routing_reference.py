from __future__ import annotations

import re
import unicodedata
from typing import Any


def normalize_plain_text(value: str) -> str:
    return unicodedata.normalize("NFKC", value).casefold().strip()


def _contains_signal(normalized_request: str, signal: str) -> bool:
    normalized_signal = normalize_plain_text(signal)
    return bool(normalized_signal) and normalized_signal in normalized_request


def _explicit_route(routes: list[dict[str, Any]], request: str) -> str | None:
    for route in routes:
        route_id = route["id"]
        pattern = re.compile(
            r"(?<![a-z0-9-])" + re.escape(normalize_plain_text(route_id)) + r"(?![a-z0-9-])"
        )
        if pattern.search(request):
            return route_id
    return None


def select_route(routing: dict[str, Any], request: str) -> str | None:
    normalized_request = normalize_plain_text(request)
    routes = routing["routes"]
    router = routing["router"]
    matching = router["matching"]

    explicit = _explicit_route(routes, normalized_request)
    if explicit is not None:
        return explicit

    weights = matching["weights"]
    minimum_score = matching["minimum_score"]
    candidates: list[tuple[int, int, str]] = []

    for route in routes:
        if any(
            _contains_signal(normalized_request, exclusion)
            for exclusion in route["exclusions"]
        ):
            continue

        score = sum(
            weights[group]
            for group, signals in route["signals"].items()
            if any(_contains_signal(normalized_request, signal) for signal in signals)
        )
        if score >= minimum_score:
            candidates.append((score, route["priority"], route["id"]))

    if candidates:
        return max(candidates)[2]

    reverse_terms = ("reverse engineer", "reverse engineering", "decompile", "disassemble")
    if any(term in normalized_request for term in reverse_terms):
        return router["fallback_route_id"]
    return None
