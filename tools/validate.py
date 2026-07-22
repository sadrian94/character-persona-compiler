from __future__ import annotations

import hashlib
import json
import math
from pathlib import Path

import yaml

from schema_validation import SchemaValidationError, validate


PROJECT_ROOT = Path(__file__).resolve().parents[1]
CHARACTERS_DIR = PROJECT_ROOT / "characters"
PLATFORMS_DIR = PROJECT_ROOT / "platforms"
DIST_DIR = PROJECT_ROOT / "dist"
SCHEMAS_DIR = PROJECT_ROOT / "schemas"
SUPPORTED_PLATFORMS = ("chatgpt", "gemini", "hermes", "generic")
PRIMARY_ARTIFACTS = {
    "chatgpt": "INSTRUCTIONS.md",
    "gemini": "GEM_INSTRUCTIONS.md",
    "hermes": "SOUL.md",
    "generic": "CHARACTER_PERSONA.md",
}
SOURCE_SCHEMAS = {
    "manifest": "character-manifest.schema.json",
    "persona": "persona.schema.json",
    "evidence": "evidence.schema.json",
    "consistency_evals": "consistency-evals.schema.json",
    "conversation_starters": "conversation-starters.schema.json",
}


def validate_schema(value: dict, schema_file: str, path: Path) -> None:
    schema = json.loads((SCHEMAS_DIR / schema_file).read_text(encoding="utf-8"))
    try:
        validate(value, schema)
    except SchemaValidationError as exc:
        raise AssertionError(f"{path}: {exc}") from exc


def load_yaml(path: Path, schema_key: str | None = None) -> dict:
    value = yaml.safe_load(path.read_text(encoding="utf-8"))
    assert isinstance(value, dict), f"{path}: root must be a mapping"
    assert value.get("schema_version") == 1, f"{path}: unsupported schema"
    if schema_key:
        validate_schema(value, SOURCE_SCHEMAS[schema_key], path)
    return value


def sha256(path: Path) -> str:
    content = path.read_text(encoding="utf-8").strip()
    return hashlib.sha256(content.encode("utf-8")).hexdigest()


def validate_platform_definitions() -> None:
    for platform in SUPPORTED_PLATFORMS:
        definition = load_yaml(PLATFORMS_DIR / platform / "platform.yaml")
        assert definition["id"] == platform
        assert definition["primary_artifact"] == PRIMARY_ARTIFACTS[platform]


def validate_build(character_id: str, platform: str, required_tokens: list[str], uncertainty_tokens: list[str]) -> None:
    output_dir = DIST_DIR / character_id / platform
    manifest_path = output_dir / "manifest.json"
    assert manifest_path.is_file(), f"missing build manifest: {manifest_path}"
    build_manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    validate_schema(build_manifest, "build-manifest.schema.json", manifest_path)
    assert build_manifest["character_id"] == character_id
    assert build_manifest["platform"] == platform

    for artifact in build_manifest["artifacts"]:
        assert (output_dir / artifact).is_file(), f"missing artifact: {platform}/{artifact}"
    for relative_path, expected_hash in build_manifest["sources"].items():
        assert sha256(PROJECT_ROOT / relative_path) == expected_hash, f"stale source: {relative_path}"

    primary = (output_dir / PRIMARY_ARTIFACTS[platform]).read_text(encoding="utf-8").lower()
    for token in required_tokens:
        assert token.lower() in primary, f"{character_id}/{platform}: missing {token!r}"
    assert any(token.lower() in primary for token in uncertainty_tokens), (
        f"{character_id}/{platform}: uncertainty rule missing"
    )


def validate_character(character_root: Path) -> str:
    manifest = load_yaml(character_root / "manifest.yaml", "manifest")
    character_id = manifest["id"]
    assert character_root.name == character_id
    assert set(manifest["platforms"]) == set(SUPPORTED_PLATFORMS)
    assert not (character_root / "adapters").exists(), (
        f"{character_id}: platform adapters belong in platforms/, not the character package"
    )

    sources = manifest["sources"]
    missing = [path for path in sources.values() if not (character_root / path).is_file()]
    assert not missing, f"{character_id}: missing source files: {missing}"

    persona = load_yaml(character_root / sources["persona"], "persona")
    evidence = load_yaml(character_root / sources["evidence"], "evidence")
    consistency = load_yaml(character_root / sources["consistency_evals"], "consistency_evals")
    starters = load_yaml(character_root / sources["conversation_starters"], "conversation_starters")
    validation = manifest["validation"]

    assert persona["relational_stance"]["premise"]
    assert persona["locale"] == manifest["language"]["output"], (
        f"{character_id}: persona locale must match manifest output language"
    )
    assert build_manifest_source_version(character_id, manifest["source_version"])
    assert {item["volume"] for item in evidence["sources"]} == set(validation["evidence_volumes"])
    assert math.isclose(sum(consistency["scoring"].values()), 1.0)
    assert len(consistency["cases"]) >= validation["minimum_smoke_cases"]
    assert starters["character_id"] == character_id and starters["starters"]

    for platform in manifest["platforms"]:
        validate_build(
            character_id,
            platform,
            validation["required_persona_tokens"],
            validation["uncertainty_tokens"],
        )

    compact_path = DIST_DIR / character_id / "chatgpt" / "CUSTOM_INSTRUCTIONS_COMPACT.md"
    compact = compact_path.read_text(encoding="utf-8")
    start = compact.index("```text\n") + len("```text\n")
    end = compact.index("\n```", start)
    assert len(compact[start:end]) <= validation["plus_custom_instructions_max_chars"]

    generic_dir = DIST_DIR / character_id / "generic"
    assert (generic_dir / "AGENTS.md").is_file()
    assert "CHARACTER_PERSONA.md" in (generic_dir / "AGENTS.md").read_text(encoding="utf-8")
    return character_id


def build_manifest_source_version(character_id: str, source_version: str) -> bool:
    for platform in SUPPORTED_PLATFORMS:
        manifest_path = DIST_DIR / character_id / platform / "manifest.json"
        build_manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
        assert build_manifest["source_version"] == source_version, f"{manifest_path}: stale source version"
        assert build_manifest["language"] == load_yaml(CHARACTERS_DIR / character_id / "manifest.yaml", "manifest")["language"]
        assert build_manifest["compiler_version"] == "0.2.0", f"{manifest_path}: unsupported compiler version"
        assert build_manifest["schema_versions"]["character_manifest"] == 1
    return True


def main() -> None:
    validate_platform_definitions()
    roots = sorted(path.parent for path in CHARACTERS_DIR.glob("*/manifest.yaml"))
    assert roots, "no character packages found"
    validated = [validate_character(root) for root in roots]
    print(f"PASS: validated {len(validated)} character package(s): {', '.join(validated)}")


if __name__ == "__main__":
    main()
