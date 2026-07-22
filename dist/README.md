# Generated artifacts

`dist/<character-id>/<platform>/` contains generated bundles that can be
installed, uploaded, or pasted into the target platform.

Do not edit `dist/` directly. Regenerate every file from
`characters/<id>/`, the platform renderers, and the build tools. Each platform
output includes a manifest and source hashes so the validator can detect stale
artifacts.

