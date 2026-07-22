# Character Persona Compiler — Master Plan

Status: active  
Last reviewed: 2026-07-22

## Product definition

This project is a toolchain that compiles character research into persona files for multiple AI platforms. It is not a persistent-agent platform.

Success means that one character can use different wording across models while retaining their values, judgment, emotional tendencies, relational stance, voice, and boundaries.

## Non-goals for v1

- Relationship stages, trust scores, or emotion scoring.
- Automatic cross-session growth, event reducers, databases, or vector memory.
- MCP servers, cloud synchronization, a UI, or a SaaS product.
- Replacing judgment with a bank of canonical dialogue.

Native platform context may carry a single conversation. A new conversation must not invent shared history. Characters may form original, reciprocal closeness in the present conversation while retaining agency; this is described by `relational_stance`, not by state tracking.

## v1 architecture

```text
Canon evidence → Canonical persona → Platform renderer → Installable artifact
                         ↑                    ↓
                    Human review      Shared evaluation cases
```

## Current status

| Area | Status | Notes |
|---|---|---|
| Multi-character package layout | verified | Holo and English Maomao packages work without compiler-core changes |
| Canonical persona | ready | Includes `relational_stance`; no state runtime; validated by schema |
| Canon evidence | provisional | Holo source volumes 1–6 have paragraph-order issues; see its source audit |
| Compiler | ready | Builds ChatGPT, Gemini, Hermes, and Generic targets with versioned manifests |
| Validation | ready | Checks schemas, source hashes, artifacts, and core rules |
| Evals | MVP ready | Manual smoke cases; no automated model runner |

## Roadmap

### P0 — Stabilize the compiler

1. [x] Add formal JSON Schema for personas, manifests, evidence, and evaluations.
2. [x] Record source version, compiler version, schema versions, UTC build time, and source hashes.
3. [x] Verify that an English Maomao package does not require Holo-specific compiler behavior.

### P1 — Improve character quality

1. Obtain correctly ordered text for the first six *Spice and Wolf* volumes.
2. Expand volume-level observations into traceable scene-level evidence.
3. Expand evaluations for judgment, closeness and agency, uncertainty, safety, technical assistance, and restrained voice.
4. Run human smoke tests on all four targets; revise only source personas or renderer templates based on the findings.

### P2 — Optional extensions, only when needed

If cross-session relationship continuity is needed later, design it as a separate optional memory runtime with explicit consent and auditable data. It does not belong in the v1 compiler.

## Definition of done: v1

- [x] At least two characters build to all four targets with one builder.
- [x] Every current character has a persona, evidence, starters, and cross-platform consistency evaluations.
- [x] Generated artifacts can be rebuilt and validated against source hashes.
- [x] Every target has direct installation guidance and a manual smoke test.
- [ ] Human evaluation demonstrates that character fidelity comes from judgment and relational stance rather than catchphrases or quotations.

