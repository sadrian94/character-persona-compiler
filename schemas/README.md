# Schema contracts

These files are Draft 2020-12 JSON Schema contracts. `tools/validate.py` uses
`tools/schema_validation.py` to validate the keywords used by this project:
`type`, `required`, `properties`, `additionalProperties`, `items`,
`enum`, `const`, `pattern`, `minLength`, `minItems`,
`minProperties`, `minimum`, `maximum`, and `uniqueItems`.

This lightweight validator keeps the project free of additional Python
dependencies. If a full JSON Schema runtime is introduced later, these schemas
remain directly reusable.

