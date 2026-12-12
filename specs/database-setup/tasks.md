# Tasks: Review Lab database setup

Work through these in order and tick each box when its "Done when" line holds. Requirements are defined in [spec.md](spec.md) and the design is in [plan.md](plan.md).

- [ ] **T1 — Testable entry point** (prerequisite for all tests)
  Make `GROUND_TRUTH_PATH` overridable through `REVIEW_LAB_GROUND_TRUTH`, and create `review-lab/tests/` with a helper that writes a synthetic answer key and a temp SQLite URL.
  *Done when:* an empty test imports `app` against a temp database without reading the real `ground_truth.json`.

- [ ] **T2 — Validate the answer key** (FR-6 AC1–2)
  Add `load_cases()` with field, type, length and duplicate-key checks. `CASES = load_cases(GROUND_TRUTH_PATH)`.
  *Done when:* tests for missing file, bad JSON, missing or unknown field, too-long value and duplicate key each raise a `RuntimeError` naming the key or index only.

- [ ] **T3 — Clear database connection error** (FR-6 AC3)
  Add `check_connection()` before `create_all()`.
  *Done when:* an unreachable URL produces one message with the host and no password.

- [ ] **T4 — Migration runner** (FR-5 AC1, AC3, AC4)
  Add the `SchemaVersion` model, the `MIGRATIONS` list and `migrate()`, with fresh-database and pre-versioning detection.
  *Done when:* a fresh database records the latest version without running steps, a pre-versioning database runs all steps once, a second start runs none, and a failing step doesn't advance the version.

- [ ] **T5 — Move the existing ALTER into migration 1** (FR-5 AC2)
  Remove the inline `ALTER` from `initialize()` and register it as migration 1, with the MySQL check kept.
  *Done when:* SQLite skips it, and on the existing MySQL volume it's a no-op that records version 1.

- [ ] **T6 — Seed upsert** (FR-1, FR-2)
  Update changed tool and case fields in place, and log updated keys only.
  *Done when:* tests show a changed title after restart, the same `id`, runs kept, `assertLogs` with keys only, and no changes on an unchanged second start.

- [ ] **T7 — Orphaned case warning** (FR-3)
  Warn about database cases missing from the JSON, with their run counts.
  *Done when:* a test removes a case with one run and sees the warning, and the row and run still exist.

- [ ] **T8 — Integrity tests** (FR-4)
  *Done when:* tests show a duplicate (tool, case), a negative count and a rating of 6 are each rejected at the database level, and a null rating is accepted.

- [ ] **T9 — Operations docs** (FR-7)
  Add the reset, backup and restore section to `review-lab/README.md`, and add `backups/` to `review-lab/.gitignore`.
  *Done when:* each command was run once against the local Docker stack and restored results appear in the dashboard.

- [ ] **T10 — Manual MySQL check and docs**
  Run `docker compose up --build` on the existing volume, confirm the saved results are intact, and update `CLAUDE.md` (test command, migration rule).
  *Done when:* the dashboard shows the previous results, the log shows the schema version, and `spec.md` status is set to **Implemented**.
