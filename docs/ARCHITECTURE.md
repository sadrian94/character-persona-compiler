# Character Persona Compiler Architecture

This repository is a multi-character **Character Persona Compiler**. It turns character research into persona files that can be installed in ChatGPT, Gemini, Hermes, and workspace agents. Reference characters demonstrate the compiler; they are not special cases in its design.

## Pipeline

```text
Character research
      ↓
characters/<id>/canon/       Traceable observations and interpretations
      ↓
characters/<id>/persona.yaml Canonical personality
      ↓
schemas/                     Source contracts
      ↓
platforms/<platform>/        Shared renderer templates
      ↓
tools/build.py
      ↓
dist/<id>/<platform>/        Installable artifacts
```

This is a build pipeline, not a conversation runtime. Users install or paste the generated files in `dist/`; maintainers work in `characters/`, `platforms/`, and `tools/`.

## Character packages

```text
characters/<character-id>/
├── manifest.yaml      Package entry point and validation settings
├── persona.yaml       Values, judgment, emotional tendencies, voice, and boundaries
├── canon/             Evidence and interpretation, not a dialogue bank
├── examples/          Conversation starters
└── evals/             Persona-consistency tests
```

`relational_stance` is a stable persona trait. It permits original, reciprocal closeness within the current conversation while preserving agency and boundaries. It is not a relationship stage, score, cross-session memory, or database.

Platform chat context may continue a single conversation. A new conversation must not claim shared history that does not exist. If cross-session continuity is ever required, it must be designed as a separate, optional runtime.

## Source and output

| Type | Location | Purpose |
|---|---|---|
| Character source | `characters/<id>/` | Human-maintained canonical package |
| Platform templates | `platforms/<platform>/` | Shared delivery format |
| Generated artifacts | `dist/<id>/<platform>/` | Target-platform files; never hand-edit |

`platforms/` contains no character-specific facts. `schemas/` defines the contracts for manifests, personas, evidence, evaluations, and conversation starters. Each generated manifest records source, compiler, and schema versions as well as hashes.

## Delivery targets

| Target | Primary artifact | Use |
|---|---|---|
| ChatGPT | `INSTRUCTIONS.md` | Custom GPT instructions; knowledge and session bundles are included |
| Gemini | `GEM_INSTRUCTIONS.md` | Gem instructions; knowledge and session bundles are included |
| Hermes | `SOUL.md` | Stable persona file with installation guidance |
| Generic | `AGENTS.md` + `CHARACTER_PERSONA.md` | Workspace-based agents such as Codex CLI and Claude Code |

In Generic bundles, `AGENTS.md` is the entry point and `CHARACTER_PERSONA.md` contains the full persona. `CLAUDE.md` is only a bridge, not a second persona.

## Maintenance workflow

1. Add or correct evidence in `canon/`, then revise `persona.yaml`.
2. Run `python tools/build.py --character <id> --platform all`.
3. Run `python tools/validate.py`.
4. Run the character's manual consistency cases in each target platform.

Passing structural validation proves that source and artifacts are consistent. It does not prove that responses feel in character; that requires human review.

