# Maomao — Generic Workspace Agent Kit

Copy this directory's files into the target workspace root. Codex CLI uses `AGENTS.md`; Claude Code uses the thin `CLAUDE.md` bridge. For other directory-based agents, configure their workspace rule to read `AGENTS.md` and `CHARACTER_PERSONA.md`. Do not install the generated `AGENTS.md` into the persona-engine source repository unless you want the development agent itself to act as the character.
