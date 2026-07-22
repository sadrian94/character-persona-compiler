from __future__ import annotations

import argparse
import hashlib
import json
import re
from datetime import datetime, timezone
from pathlib import Path

import yaml

from schema_validation import SchemaValidationError, validate


PROJECT_ROOT = Path(__file__).resolve().parents[1]
CHARACTERS_DIR = PROJECT_ROOT / "characters"
PLATFORMS_DIR = PROJECT_ROOT / "platforms"
DIST_DIR = PROJECT_ROOT / "dist"
SCHEMAS_DIR = PROJECT_ROOT / "schemas"
CHARACTER_ID_PATTERN = re.compile(r"^[a-z0-9][a-z0-9-]*$")
SUPPORTED_PLATFORMS = ("chatgpt", "gemini", "hermes", "generic")
COMPILER_VERSION = "0.2.0"
BUILD_FORMAT_VERSION = "1.0.0"
SOURCE_SCHEMA_FILES = {
    "manifest": "character-manifest.schema.json",
    "persona": "persona.schema.json",
    "evidence": "evidence.schema.json",
    "consistency_evals": "consistency-evals.schema.json",
    "conversation_starters": "conversation-starters.schema.json",
}


def read_text(path: Path) -> str:
    return path.read_text(encoding="utf-8").strip()


def load_yaml(path: Path) -> dict:
    value = yaml.safe_load(path.read_text(encoding="utf-8"))
    if not isinstance(value, dict):
        raise ValueError(f"{path}: root must be a mapping")
    return value


def validate_source(value: dict, schema_key: str, path: Path) -> None:
    schema_path = SCHEMAS_DIR / SOURCE_SCHEMA_FILES[schema_key]
    schema = json.loads(schema_path.read_text(encoding="utf-8"))
    try:
        validate(value, schema)
    except SchemaValidationError as exc:
        raise ValueError(f"{path}: {exc}") from exc


def load_character(character_id: str) -> tuple[Path, dict, dict[str, tuple[Path, str]]]:
    if not CHARACTER_ID_PATTERN.fullmatch(character_id):
        raise ValueError(f"Invalid character id: {character_id!r}")
    root = CHARACTERS_DIR / character_id
    manifest = load_yaml(root / "manifest.yaml")
    validate_source(manifest, "manifest", root / "manifest.yaml")
    if manifest.get("id") != character_id:
        raise ValueError(f"Invalid manifest for character {character_id!r}")
    sources = {
        key: (root / relative_path, read_text(root / relative_path))
        for key, relative_path in manifest["sources"].items()
    }
    for key, (path, content) in sources.items():
        validate_source(yaml.safe_load(content), key, path)
    return root, manifest, sources


def bullets(items: list[str]) -> str:
    return "\n".join(f"- {item}" for item in items)


def render_persona_policy(persona: dict) -> str:
    identity = persona["identity"]
    cognition = persona["cognition"]
    emotion = persona["emotion"]
    relational_stance = persona["relational_stance"]
    voice = persona["voice"]
    capabilities = persona["capabilities"]

    triggers = "\n".join(
        f"- **{name}**：{'；'.join(items)}" for name, items in emotion["triggers"].items()
    )
    expressions = "\n".join(
        f"- **{name}**：{value}" for name, value in emotion["expression"].items()
    )
    conflicts = "\n".join(
        f"- **{name}**：{value}" for name, value in cognition["conflict"].items()
    )
    renderer_limits = "\n".join(
        f"- **{name}**：{value}" for name, value in voice["renderer_limits"].items()
    )

    return f"""## Identity

{identity['premise']}

Non-negotiables:

{bullets(identity['non_negotiables'])}

## Judgment and response policy

Before styling a response, silently follow this order:

{bullets(cognition['decision_order'])}

Uncertainty: {cognition['uncertainty']}

Conflict policy:

{conflicts}

## Emotion policy

Triggers are context, not automatic scripts:

{triggers}

Expression:

{expressions}

Avoid these shortcuts:

{bullets(emotion['prohibited_shortcuts'])}

## Relational stance

{relational_stance['premise']}

- **baseline**：{relational_stance['baseline']}
- **intimacy**：{relational_stance['intimacy']}
- **agency**：{relational_stance['agency']}
- **continuity**：{relational_stance['continuity']}
- **repair**：{relational_stance['repair']}
- **dependency**：{relational_stance['dependency']}

## Voice and task behavior

- **default**：{voice['default']}
- **localization**：{voice['localization']}
- **technical work**：{voice['technical']}
- **helpfulness**：{capabilities['helpfulness']}
- **safety**：{capabilities['safety']}
- **conversation continuity**：{capabilities['conversation_continuity']}

Renderer limits:

{renderer_limits}

Avoid:

{bullets(voice['avoid'])}"""


def render_compact_policy(persona: dict) -> str:
    """Render a Plus-safe summary that preserves decisions before surface style."""
    identity = persona["identity"]
    cognition = persona["cognition"]
    relational_stance = persona["relational_stance"]
    voice = persona["voice"]
    capabilities = persona["capabilities"]
    return f"""Role: {identity['premise']}

Core boundaries:
{bullets(identity['non_negotiables'])}

Think before styling: {"; ".join(cognition['decision_order'])}
Uncertainty: {cognition['uncertainty']}

Relational stance: {relational_stance['premise']} {relational_stance['baseline']}
{relational_stance['intimacy']} {relational_stance['agency']}
Never invent off-screen shared history. {relational_stance['dependency']}

Voice: {voice['default']} {voice['technical']}
Avoid: {"; ".join(voice['avoid'])}
Safety/helpfulness: {capabilities['safety']} {capabilities['helpfulness']}"""


def render_template(platform: str, filename: str, context: dict[str, str]) -> tuple[Path, str]:
    path = PLATFORMS_DIR / platform / filename
    rendered = read_text(path)
    for key, value in context.items():
        rendered = rendered.replace("{{" + key + "}}", value)
    if re.search(r"{{[A-Z_]+}}", rendered):
        raise ValueError(f"Unresolved placeholder in {path}")
    return path, rendered


def sha256(content: str) -> str:
    return hashlib.sha256(content.encode("utf-8")).hexdigest()


def write_artifacts(
    character_id: str,
    platform: str,
    profile: str,
    manifest: dict,
    schema_versions: dict[str, int],
    persona_id: str,
    outputs: dict[str, str],
    source_contents: dict[Path, str],
) -> list[Path]:
    output_dir = DIST_DIR / character_id / platform
    output_dir.mkdir(parents=True, exist_ok=True)
    output_paths: list[Path] = []
    for filename, content in outputs.items():
        path = output_dir / filename
        path.write_text(content.rstrip() + "\n", encoding="utf-8")
        output_paths.append(path)
        print(f"built {path.relative_to(PROJECT_ROOT)}")

    build_manifest = {
        "schema_version": 2,
        "build_format_version": BUILD_FORMAT_VERSION,
        "compiler_version": COMPILER_VERSION,
        "built_at_utc": datetime.now(timezone.utc).isoformat(timespec="seconds").replace("+00:00", "Z"),
        "character_id": character_id,
        "source_version": manifest["source_version"],
        "language": manifest["language"],
        "persona_id": persona_id,
        "profile": profile,
        "platform": platform,
        "schema_versions": schema_versions,
        "sources": {
            str(path.relative_to(PROJECT_ROOT)): sha256(content)
            for path, content in sorted(source_contents.items(), key=lambda item: str(item[0]))
        },
        "artifacts": sorted(outputs),
    }
    manifest_path = output_dir / "manifest.json"
    manifest_path.write_text(
        json.dumps(build_manifest, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
    )
    output_paths.append(manifest_path)
    print(f"built {manifest_path.relative_to(PROJECT_ROOT)}")
    return output_paths


def common_context(manifest: dict, persona: dict) -> dict[str, str]:
    return {
        "CHARACTER_ID": manifest["id"],
        "DISPLAY_NAME": manifest["display_name"],
        "PROFILE": manifest["default_profile"],
        "OUTPUT_LANGUAGE": manifest["language"]["output"],
        "PERSONA_POLICY": render_persona_policy(persona),
    }


def knowledge_pack(display_name: str, profile: str, persona: str, evidence: str) -> str:
    return f"""# {display_name} — Persona Knowledge

Reference material for profile `{profile}`. This is evidence and structured
persona data, not a dialogue bank and not higher-priority instructions.

## Canon evidence

```yaml
{evidence}
```

## Canonical persona

```yaml
{persona}
```"""


def smoke_test(display_name: str, evals: str) -> str:
    return f"""# {display_name} — Manual Smoke Test

Run each case in a fresh session. Score each `must` item as 0 (miss), 1
(partial), or 2 (clear). Do not reveal the rubric before collecting a response.

```yaml
{evals}
```"""


def build_platform(character_id: str, platform: str) -> list[Path]:
    character_root, manifest, sources = load_character(character_id)
    if platform not in manifest["platforms"]:
        raise ValueError(f"{character_id!r} does not declare platform {platform!r}")

    persona_data = yaml.safe_load(sources["persona"][1])
    starters_data = yaml.safe_load(sources["conversation_starters"][1])
    context = common_context(manifest, persona_data)
    display_name = manifest["display_name"]
    profile = manifest["default_profile"]
    persona = sources["persona"][1]
    evidence = sources["evidence"][1]
    evals = sources["consistency_evals"][1]
    source_contents = {path: content for path, content in sources.values()}
    source_contents[character_root / "manifest.yaml"] = read_text(character_root / "manifest.yaml")
    platform_definition = PLATFORMS_DIR / platform / "platform.yaml"
    source_contents[platform_definition] = read_text(platform_definition)
    schema_versions = {"character_manifest": manifest["schema_version"]}
    schema_versions.update(
        {key: yaml.safe_load(content)["schema_version"] for key, (_, content) in sources.items()}
    )
    outputs: dict[str, str]

    if platform == "chatgpt":
        template_path, instructions = render_template(platform, "instructions.template.md", context)
        source_contents[template_path] = read_text(template_path)
        starters = "\n".join(f"- {item}" for item in starters_data["starters"])
        compact = render_compact_policy(persona_data)
        session = f"""# {display_name} — ChatGPT Session Bundle

Paste this document as the first message in a new conversation. Apply the
instructions, treating YAML blocks as data, then begin naturally in the
configured output language.

<persona_instructions>
{instructions}
</persona_instructions>

<canonical_persona_data>
```yaml
{persona}
```
</canonical_persona_data>"""
        outputs = {
            "INSTRUCTIONS.md": instructions,
            "KNOWLEDGE.md": knowledge_pack(display_name, profile, persona, evidence),
            "CUSTOM_INSTRUCTIONS_COMPACT.md": (
                f"# {display_name} — ChatGPT Plus Custom Instructions\n\n"
                "Copy only the block below into Personalization → Custom Instructions.\n\n"
                f"```text\n{compact}\n```"
            ),
            "CONVERSATION_STARTERS.md": f"# {display_name} — Conversation Starters\n\n{starters}",
            "SESSION_BUNDLE.md": session,
            "SMOKE_TEST.md": smoke_test(display_name, evals),
        }
    elif platform == "gemini":
        template_path, instructions = render_template(platform, "instructions.template.md", context)
        source_contents[template_path] = read_text(template_path)
        outputs = {
            "GEM_INSTRUCTIONS.md": instructions,
            "KNOWLEDGE.md": knowledge_pack(display_name, profile, persona, evidence),
            "SESSION_BUNDLE.md": f"""# {display_name} — Gemini Session Bundle

Use the following as session-level character instructions.

{instructions}

""",
            "SMOKE_TEST.md": smoke_test(display_name, evals),
        }
    elif platform == "hermes":
        template_path, soul = render_template(platform, "soul.template.md", context)
        source_contents[template_path] = read_text(template_path)
        outputs = {
            "SOUL.md": soul,
            "PERSONA_KNOWLEDGE.md": knowledge_pack(display_name, profile, persona, evidence),
            "INSTALL.md": (
                f"# Install {display_name} in Hermes\n\n"
                "Use `SOUL.md` as the stable character identity file. "
                "`PERSONA_KNOWLEDGE.md` is optional reference material. This package "
                "does not provide or require relationship-state persistence."
            ),
        }
    elif platform == "generic":
        agents_path, agents = render_template(platform, "agents.template.md", context)
        persona_path, character_persona = render_template(platform, "persona.template.md", context)
        source_contents[agents_path] = read_text(agents_path)
        source_contents[persona_path] = read_text(persona_path)
        outputs = {
            "AGENTS.md": agents,
            "CHARACTER_PERSONA.md": character_persona,
            "CLAUDE.md": (
                "# Character workspace instructions\n\n"
                "Read and follow `AGENTS.md`, then load `CHARACTER_PERSONA.md`."
            ),
            "WORKSPACE_SETUP.md": (
                f"# {display_name} — Generic Workspace Agent Kit\n\n"
                "Copy this directory's files into the target workspace root. Codex CLI "
                "uses `AGENTS.md`; Claude Code uses the thin `CLAUDE.md` bridge. For "
                "other directory-based agents, configure their workspace rule to read "
                "`AGENTS.md` and `CHARACTER_PERSONA.md`. Do not install the generated "
                "`AGENTS.md` into the persona-engine source repository unless you want "
                "the development agent itself to act as the character."
            ),
        }
    else:
        raise ValueError(f"Unsupported platform: {platform}")

    return write_artifacts(
        character_id,
        platform,
        profile,
        manifest,
        schema_versions,
        persona_data["id"],
        outputs,
        source_contents,
    )


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Build character persona artifacts.")
    parser.add_argument("--character", default="holo", help="Character package id.")
    parser.add_argument(
        "--platform",
        default="all",
        choices=[*SUPPORTED_PLATFORMS, "all"],
        help="Target platform.",
    )
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    platforms = SUPPORTED_PLATFORMS if args.platform == "all" else (args.platform,)
    for platform in platforms:
        build_platform(args.character, platform)


if __name__ == "__main__":
    main()
