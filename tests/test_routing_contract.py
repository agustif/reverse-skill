from __future__ import annotations

import re
import unittest
from pathlib import PurePosixPath

from repository_validation import (
    ROUTING_CASES_PATH,
    ROUTING_PATH,
    SKILLS_ROOT,
    load_json_strict,
    parse_skill_frontmatter,
)
from routing_reference import select_route


SIGNAL_GROUPS = frozenset({"artifacts", "intents", "tools", "topics"})
REQUIRED_ROUTE_FIELDS = frozenset(
    {"id", "skill", "priority", "summary", "signals", "exclusions"}
)
OPTIONAL_ROUTE_FIELDS = frozenset({"constraints"})
SUPPORT_DIRECTORY_NAMES = frozenset({"config", "ops", "references"})
ROUTE_ID_PATTERN = re.compile(r"^[a-z0-9]+(?:-[a-z0-9]+)*$")


def is_nonempty_string(value: object) -> bool:
    return isinstance(value, str) and bool(value.strip())


def is_integer(value: object) -> bool:
    return isinstance(value, int) and not isinstance(value, bool)


class RoutingContractTests(unittest.TestCase):
    maxDiff = None

    def setUp(self) -> None:
        routing = load_json_strict(ROUTING_PATH)
        self.assertIsInstance(routing, dict)
        self.routing = routing

    def test_router_configuration_types(self) -> None:
        self.assertTrue(is_integer(self.routing.get("schema_version")))
        self.assertGreater(self.routing["schema_version"], 0)

        router = self.routing.get("router")
        self.assertIsInstance(router, dict)
        self.assertTrue(is_nonempty_string(router.get("out_of_domain_behavior")))
        self.assertTrue(is_nonempty_string(router.get("fallback_route_id")))
        self.assertTrue(is_nonempty_string(router.get("unknown_artifact_route_id")))

        domain = router.get("domain")
        self.assertIsInstance(domain, list)
        self.assertTrue(domain)
        self.assertTrue(all(is_nonempty_string(value) for value in domain))

        matching = router.get("matching")
        self.assertIsInstance(matching, dict)
        self.assertIs(matching.get("plain_text_only"), True)
        self.assertIs(matching.get("one_match_per_group"), True)
        self.assertTrue(is_integer(matching.get("minimum_score")))
        self.assertGreater(matching["minimum_score"], 0)

        normalization = matching.get("normalization")
        self.assertIsInstance(normalization, list)
        self.assertTrue(normalization)
        self.assertTrue(all(is_nonempty_string(value) for value in normalization))

        weights = matching.get("weights")
        self.assertIsInstance(weights, dict)
        self.assertEqual(set(weights), SIGNAL_GROUPS)
        self.assertTrue(all(is_integer(value) and value > 0 for value in weights.values()))

        tie_breakers = matching.get("tie_breakers")
        self.assertIsInstance(tie_breakers, list)
        self.assertTrue(tie_breakers)
        self.assertTrue(all(is_nonempty_string(value) for value in tie_breakers))

    def test_route_fields_signals_priorities_and_targets(self) -> None:
        routes = self.routing.get("routes")
        self.assertIsInstance(routes, list)
        self.assertTrue(routes)

        route_ids: set[str] = set()
        priorities: set[int] = set()
        route_targets: set[str] = set()

        for index, route in enumerate(routes):
            with self.subTest(route_index=index):
                self.assertIsInstance(route, dict)
                self.assertTrue(REQUIRED_ROUTE_FIELDS.issubset(route))
                self.assertFalse(set(route) - REQUIRED_ROUTE_FIELDS - OPTIONAL_ROUTE_FIELDS)

                route_id = route["id"]
                self.assertTrue(is_nonempty_string(route_id))
                self.assertRegex(route_id, ROUTE_ID_PATTERN)
                self.assertNotIn(route_id, route_ids)
                route_ids.add(route_id)

                priority = route["priority"]
                self.assertTrue(is_integer(priority))
                self.assertGreater(priority, 0)
                self.assertNotIn(priority, priorities)
                priorities.add(priority)

                self.assertTrue(is_nonempty_string(route["summary"]))

                signals = route["signals"]
                self.assertIsInstance(signals, dict)
                self.assertEqual(set(signals), SIGNAL_GROUPS)
                for group, values in signals.items():
                    with self.subTest(route_id=route_id, signal_group=group):
                        self.assertIsInstance(values, list)
                        if group != "tools":
                            self.assertTrue(values)
                        self.assertTrue(all(is_nonempty_string(value) for value in values))
                        normalized_values = [value.casefold().strip() for value in values]
                        self.assertEqual(len(normalized_values), len(set(normalized_values)))

                exclusions = route["exclusions"]
                self.assertIsInstance(exclusions, list)
                self.assertTrue(all(is_nonempty_string(value) for value in exclusions))
                normalized_exclusions = [value.casefold().strip() for value in exclusions]
                self.assertEqual(len(normalized_exclusions), len(set(normalized_exclusions)))

                constraints = route.get("constraints")
                if constraints is not None:
                    self.assertIsInstance(constraints, dict)
                    self.assertTrue(constraints)
                    self.assertTrue(all(is_nonempty_string(key) for key in constraints))
                    self.assertTrue(
                        all(isinstance(value, (str, int, bool)) for value in constraints.values())
                    )

                raw_target = route["skill"]
                self.assertTrue(is_nonempty_string(raw_target))
                self.assertNotIn("\\", raw_target)
                target = PurePosixPath(raw_target)
                self.assertFalse(target.is_absolute())
                self.assertNotIn("..", target.parts)
                self.assertEqual(target.name, "SKILL.md")
                self.assertEqual(len(target.parts), 2)
                self.assertNotIn(target.parts[0], SUPPORT_DIRECTORY_NAMES)
                self.assertNotIn(raw_target, route_targets)
                route_targets.add(raw_target)

                target_path = SKILLS_ROOT / target
                self.assertTrue(target_path.is_file())
                self.assertFalse(target_path.is_symlink())
                frontmatter = parse_skill_frontmatter(target_path)
                self.assertEqual(frontmatter.name, route_id)
                self.assertEqual(target.parts[0], route_id)

        module_targets = {
            f"{path.name}/SKILL.md"
            for path in SKILLS_ROOT.iterdir()
            if path.is_dir() and path.name not in SUPPORT_DIRECTORY_NAMES
        }
        self.assertEqual(route_targets, module_targets)

        router = self.routing["router"]
        self.assertIn(router["fallback_route_id"], route_ids)
        self.assertIn(router["unknown_artifact_route_id"], route_ids)

    def test_declarative_routing_cases(self) -> None:
        case_document = load_json_strict(ROUTING_CASES_PATH)
        self.assertIsInstance(case_document, dict)
        self.assertEqual(set(case_document), {"schema_version", "cases"})
        self.assertEqual(case_document["schema_version"], 1)

        cases = case_document["cases"]
        self.assertIsInstance(cases, list)
        self.assertTrue(cases)
        names: set[str] = set()
        for case in cases:
            self.assertIsInstance(case, dict)
            self.assertEqual(set(case), {"name", "query", "expected_route_id"})
            self.assertTrue(is_nonempty_string(case["name"]))
            self.assertTrue(is_nonempty_string(case["query"]))
            self.assertTrue(is_nonempty_string(case["expected_route_id"]))
            self.assertNotIn(case["name"], names)
            names.add(case["name"])

            with self.subTest(case=case["name"]):
                self.assertEqual(
                    select_route(self.routing, case["query"]),
                    case["expected_route_id"],
                )

if __name__ == "__main__":
    unittest.main()
