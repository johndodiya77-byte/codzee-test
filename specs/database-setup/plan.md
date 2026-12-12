# Plan: Review Lab database setup

Implements [spec.md](spec.md). The work is broken down in [tasks.md](tasks.md).

## 1. Startup sequence

```
initialize()
  ├─ load_cases()        # read + validate ground_truth.json          (FR-6)
  ├─ check_connection()  # SELECT 1 with a clear error                (FR-6)
  ├─ db.create_all()     # create missing tables                      (FR-1)
  ├─ migrate()           # apply pending numbered migrations          (FR-5)
  └─ seed_database()     # upsert tools and cases, report orphans     (FR-1–3)
```

All of this stays in `review-lab/app.py`, matching the current single-module style. If it grows past about 100 lines it moves to `review-lab/database.py`, imported by `app.py`.

## 2. Design by requirement

### FR-6 — `load_cases(path) -> list[dict]`
- Replaces the module-level `json.loads(...)`. `CASES` keeps its name so the rest of the app doesn't change.
- Required fields come from the model: `{c.name for c in BenchmarkCase.__table__.columns} - {"id"}`. The validation then can't drift from the schema.
- It checks the list type, the exact field set, string types, `len(value) <= column.type.length` for `String` columns, and unique keys.
- It raises `RuntimeError` with the index or key only.
- `check_connection()` wraps `db.session.execute(text("SELECT 1"))`. It catches `OperationalError` and reports `db.engine.url.host`; the password never appears.

### FR-5 — In-house migrations
- New model `SchemaVersion(id=1, version=int)`, created by `create_all()`.
- `MIGRATIONS: list[tuple[int, Callable[[Connection], None]]]` is kept in order.
- `migrate()`:
  1. Read the current version. If there's no row, it's a fresh database: record the latest version without running any steps, since `create_all()` already built the current schema.
  2. For an existing pre-versioning database (tables exist but no version row), treat the version as 0 and run everything. Each step must be idempotent.
  3. Run each pending step inside `db.engine.begin()` and write the version after it succeeds.
- Migration 1 is the current nullable-ratings `ALTER`, moved out of `initialize()` without changes. It keeps the MySQL dialect check and the column inspection.
- Alembic was rejected: it's too much setup for three tables in a local tool, and it adds a dependency.

The "fresh database" and "pre-versioning database" cases are told apart by whether `review_run` existed **before** `create_all()` ran. `migrate()` receives that flag from `initialize()`.

### FR-1 / FR-2 / FR-3 — `seed_database()` upsert
- Tools: match by `slug` and update `name`/`kind` if they differ.
- Cases: match by `key`. For each field in the validated record, set it only if it differs, and collect the changed keys.
- Commit once and log `"Updated cases: BENCH-03, SEC-01"` (keys only).
- Orphans: `existing_keys - json_keys`. For each one, count its `ReviewRun` rows and log a warning. Nothing is deleted.

### FR-4 — Integrity
This is already handled by `ReviewRun.__table_args__`. The work is to **prove** it with tests, plus one note: `create_all()` doesn't add constraints to an existing MySQL table. Any future constraint change must therefore be a migration (FR-5).

### FR-7 — Operations
- A documentation-only README section:
  - Reset results only: `docker compose exec db mysql ... -e "DELETE FROM review_run"`.
  - Full reset: `docker compose down -v`.
  - Backup: `docker compose exec db mysqldump ... > backups/review_lab-YYYYMMDD.sql`.
  - Restore: `docker compose exec -T db mysql ... < file`.
- Add `backups/` to `review-lab/.gitignore`.

## 3. Reuse
- The `BenchmarkCase`, `ReviewTool`, `ReviewRun` models and `CONTROL_CATEGORY` in `review-lab/app.py`.
- `seed_data.TOOLS`.
- The existing `inspect(db.engine).get_columns(...)` pattern in `initialize()`, used for migration 1.

## 4. Testing

New file `review-lab/tests/test_database.py`, standard-library `unittest`, run with:

```sh
cd review-lab && DATABASE_URL=sqlite:///:memory: python3 -m unittest discover -s tests -v
```

- Each test gets a fresh temp SQLite file and a synthetic `ground_truth.json` written to a temp dir. It never reads the real answer key.
- This needs `GROUND_TRUTH_PATH` to be overridable through the `REVIEW_LAB_GROUND_TRUTH` env var (default unchanged).
- Coverage: FR-1 AC1–2, FR-2 AC1–3 (using `assertLogs`), FR-3 AC1, FR-4 AC1–3, FR-5 AC1–4 (simulating a pre-versioning database with a manual table), FR-6 AC1–3.
- Manual check on MySQL: `docker compose up --build` on the existing volume. Results are kept and the log shows the version.

## 5. Risks
- **MySQL vs SQLite differences:** `ALTER ... MODIFY` is MySQL-only. Migrations must check the dialect, and SQLite tests cover the non-MySQL path. Run the MySQL manual check before merging.
- **Importing `app` has side effects** (it reads the answer key and builds the engine): tests must set env vars before the import.
- **iCloud Drive folder:** a bind-mounted SQLite file or backup can sync mid-write. Keep test databases in a temp dir, and keep backups out of iCloud if they're large.
