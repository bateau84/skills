# python-how-to Reviewer Assessment

Domain-specific review guidance for any agent performing assessment. It does not establish product decisions or prove correctness by itself.

## Review criteria

Trace each proposed skill to a decision the task actually requires. For example, an annotation-only correction belongs to static typing. Decoding external data also calls for runtime validation. When the answer supplies runnable advice, check that:

- Python/library/version/environment assumptions are explicit where syntax/API behavior differs;
- examples run in the stated environment or are clearly illustrative, with imports/dependencies/setup sufficient to reproduce;
- simplified snippets do not omit cleanup, exception, async, security, typing, or state requirements that make the recommended production use unsafe;
- mutable defaults/import side effects/virtualenv/package-manager details do not undermine the example silently;
- version-sensitive facts are checked against current authoritative docs/tool output when consequential;
- destructive/system commands state their effects and platform assumptions.
