# Agentic AI in Banking, Chapter 10: Model Risk Management for Agentic AI
# Section: Programmatic Detection of Ontological Conflicts
# Illustrative code: simplified to show a pattern, not production-ready.
# https://github.com/crazyaiml/agentic-ai-in-banking

# Minimal ontology conflict scanner for agentic banking systems.
# This checks for duplicate source mappings, circular dependencies, and protected-attribute proxies.

import re
from dataclasses import dataclass, field
from typing import Dict, List, Set

PROTECTED_PROXY_TERMS = {
    "race", "gender", "age", "marital_status", "national_origin",
    "religion", "zip_code_proxy", "ethnicity_proxy"
}

@dataclass
class OntologyEntity:
    name: str
    version: str
    source_mapping: str
    definition: str
    depends_on: List[str] = field(default_factory=list)
    allowed_use_cases: Set[str] = field(default_factory=set)


def detect_duplicate_source_mappings(entities: list[OntologyEntity]) -> list[str]:
    seen: Dict[str, str] = {}
    conflicts = []
    for entity in entities:
        existing = seen.get(entity.source_mapping)
        if existing and existing != entity.name:
            conflicts.append(
                f"Source mapping conflict: {entity.name} and {existing} both map to {entity.source_mapping}"
            )
        seen[entity.source_mapping] = entity.name
    return conflicts


def detect_protected_proxy_terms(entities: list[OntologyEntity]) -> list[str]:
    violations = []
    for entity in entities:
        text = f"{entity.name} {entity.definition} {entity.source_mapping}".lower()
        for proxy in PROTECTED_PROXY_TERMS:
            # Whole words only ("_" counts as a separator): "age" matches customer_age, not mortgage
            if re.search(rf"(?<![a-z0-9]){re.escape(proxy)}(?![a-z0-9])", text):
                violations.append(f"Potential protected-attribute proxy in ontology entity: {entity.name}")
    return violations


def detect_cycles(entities: list[OntologyEntity]) -> list[str]:
    graph = {entity.name: entity.depends_on for entity in entities}
    visiting, visited, cycles = set(), set(), []

    def dfs(node: str, path: list[str]):
        if node in visiting:
            cycle_start = path.index(node)           # path already ends with node
            cycles.append(" -> ".join(path[cycle_start:]))
            return
        if node in visited:
            return
        visiting.add(node)
        for neighbor in graph.get(node, []):
            dfs(neighbor, path + [neighbor])
        visiting.remove(node)
        visited.add(node)

    for entity_name in graph:
        dfs(entity_name, [entity_name])
    return cycles


def validate_ontology_release(entities: list[OntologyEntity]) -> list[str]:
    findings = []
    findings.extend(detect_duplicate_source_mappings(entities))
    findings.extend(detect_protected_proxy_terms(entities))
    findings.extend([f"Circular ontology dependency: {cycle}" for cycle in detect_cycles(entities)])
    return findings
