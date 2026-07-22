# Platform renderers

This directory contains only cross-character delivery formats. It currently
supports four targets:

- `chatgpt/`: Custom GPT instructions, regular session bundles, and Plus
  Custom Instructions.
- `gemini/`: Gem instructions, knowledge files, and session bundles.
- `hermes/`: `SOUL.md`, persona references, and installation guidance.
- `generic/`: A workspace or directory-based agent kit whose primary entry
  point is `AGENTS.md`.

Templates must not contain Holo-specific or other character-specific persona
facts. The builder renders `characters/<id>/persona.yaml` into a template and
writes the result to `dist/<id>/<platform>/`.

The `generic` target is suited to Codex CLI, Claude Code, Antigravity CLI, and
other agents that read workspace instructions. Its standard bundle consists of
`AGENTS.md` and `CHARACTER_PERSONA.md`. If a platform uses another entry
filename, add only a thin bridge rather than duplicating the persona.

