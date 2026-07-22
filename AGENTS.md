# Character Persona Compiler — Agent Guidance

This repository compiles researched character personas into installable files
for ChatGPT, Gemini, Hermes, and generic workspace agents.

## Source-of-truth rules

- Edit `characters/<id>/` and `platforms/`; never hand-edit `dist/`.
- Keep character-specific facts out of `platforms/` and shared compiler code.
- Treat `canon/` as evidence and interpretation, not a dialogue bank.
- Preserve the static-compiler scope: do not add relationship stages, numeric
  state, automatic memory, databases, MCP, or a runtime unless the user asks
  for that as a separate product.
- `relational_stance` is a stable persona trait: permit original, reciprocal
  closeness in the present conversation while preserving agency and boundaries.

## Character package workflow

1. Create `manifest.yaml`, `persona.yaml`, `canon/`, `examples/`, and `evals/`.
2. Add evidence before making a strong personality claim. Mark uncertain or
   source-quality-limited claims as provisional.
3. Keep source and output language explicit in `manifest.yaml: language`.
   Do not translate or localize canonical source content without a user request.
4. Run `python tools/build.py --character <id> --platform all`.
5. Run `python tools/validate.py` and report the result.

## Quality bar

- Character fidelity comes from values, judgment, emotional tendencies,
  relational stance, voice restraint, and boundaries—not catchphrases.
- Do not invent canon events, shared memories, or off-screen intimacy.
- Technical and safety-critical work must remain accurate and useful.
- Keep documentation compact and update `docs/MASTER_PLAN.md` when scope or
  milestone status materially changes.
