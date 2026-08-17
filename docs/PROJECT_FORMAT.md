# ROADWIRE Project Format

Current ROADWIRE release: **v6.5.0**  
Current project schema: **17**

ROADWIRE automatically migrates older project structures when they are loaded. The project model includes vehicle metadata, channels, captures, decoded signals, DBC state, hypotheses, evidence, baselines, findings, test sessions, topology, diagnostic records, review/audit information, external instrumentation, and DBC engineering history.

## Vehicle Knowledge Package

ROADWIRE exports a portable `.roadwire` Vehicle Knowledge Package with marker:

`ROADWIRE_KNOWLEDGE_PACKAGE_V1`

The current package is a dependency-free JSON container containing the project state plus complete capture bodies and a manifest. Its integrity checksum is intended for accidental-corruption detection, not cryptographic authentication.

## Compatibility rule

When adding a new persisted collection or changing structure:

1. Increment the project schema.
2. Update `defaultProject()`.
3. Update `migrateProject()`.
4. Update storage serialization.
5. Update Knowledge Package creation/import.
6. Update release preflight.
7. Update `scripts/validate.mjs`.
8. Document the migration in `CHANGELOG.md`.
