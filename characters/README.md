# Character packages

Each character is an independent source package:

```text
characters/<character-id>/
├── manifest.yaml
├── persona.yaml
├── canon/
├── evals/
└── examples/
```

`manifest.yaml` declares the character ID, profile, source paths, supported
platforms, and validation rules. A package contains stable personality and
evaluation material; it does not contain relationship stages, numeric state, or
cross-session memory.

Shared platform formats belong in the repository-level `platforms/` directory.
Character packages do not contain generated platform artifacts. Tools discover
characters through their manifests and must not hard-code a specific character
such as `holo` into the compiler.

[Holo](holo/) and [Maomao](maomao/) are built with the same compiler. Add a new
character as a new directory rather than changing an existing package.

