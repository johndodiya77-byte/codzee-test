# Spec: Review Lab database setup

- **Status:** Draft
- **Branch:** `feature/database-setup`
- **Scope:** `review-lab/` (Flask-SQLAlchemy + MySQL 8.4 via Docker Compose)
- **Next:** [plan.md](plan.md) (how) → [tasks.md](tasks.md) (ordered work)

## 1. Overview

Review Lab stores human-labelled results from GitHub code review tools in a local MySQL database. The database has to set itself up on first start without manual steps. It must keep recorded results across restarts and changes to the answer key, and enforce the scoring rules that the dashboard depends on.

### Goals
- One-command setup: `docker compose up --build` produces a ready, seeded database.
- Safe restarts: startup can run any number of times without duplicating or losing data.
- Answer-key changes in `ground_truth.json` reach the database without wiping results.
- Schema changes are applied in a predictable, versioned way.

### Non-goals
- Production deployment, public hosting, authentication or multi-user access.
- Remote or managed databases.
- A general-purpose migration framework.

## 2. Current behaviour (baseline)

This describes the code as it is today in `review-lab/app.py`, `seed_data.py`, `compose.yaml` and `.env.example`.

### Configuration
- `DATABASE_URL` comes from the environment. The default is `mysql+pymysql://review_lab:review_lab_local_only@127.0.0.1:3306/review_lab?charset=utf8mb4`. Compose overrides it to point at the `db` service.
- The Compose `db` service is `mysql:8.4` with a `mysqladmin ping` healthcheck. `web` waits for `service_healthy`.
- Data lives in the named volume `review_lab_mysql`. `docker compose down -v` deletes it.
- The web port is published only on `127.0.0.1:5050`.

### Schema
| Table | Columns | Constraints |
|---|---|---|
| `review_tool` | `id`, `slug` (40), `name` (100), `kind` (100) | `slug` unique |
| `benchmark_case` | `id`, `key` (30), `title` (180), `category` (80), `severity` (20), `target` (text), `description` (text), `fixture` (200) | `key` unique |
| `review_run` | `id`, `tool_id` → `review_tool`, `case_id` → `benchmark_case`, `pr_url` (500, null), `expected_found` (bool), `additional_valid`, `false_positives`, `duplicates` (int, default 0), `duration_seconds` (null), `actionability`, `clarity`, `severity_accuracy` (null), `notes` (text, null), `created_at` | `ck_run_*_nonnegative` on the three counts; `ck_run_*_range` (1–5) on the three ratings; `uq_one_run_per_tool_case` |

### Startup (`initialize()`)
1. `db.create_all()` creates missing tables. It does **not** alter tables that already exist.
2. On MySQL only, an inline `ALTER TABLE ... MODIFY COLUMN ... NULL` makes the three rating columns nullable if they aren't already.
3. `seed_database()` inserts tools from `seed_data.TOOLS` (matched by `slug`) and cases from `ground_truth.json` (matched by `key`). It **only inserts**: if a case already exists, its row is never updated.

### Answer key
- `review-lab/ground_truth.json` is a JSON array of objects with exactly the `benchmark_case` fields other than `id`. It is ignored by Git and is private.
- The app raises `RuntimeError` at import if the file is missing. The contents are not validated.
- Suites are chosen by key prefix (`SEC-` security, `CASE-` mixed, `BENCH-` full). Cases whose `category` equals `CONTROL_CATEGORY` contain no defect and are excluded from recall.

### Known gaps
- G1: Edits to an existing case in `ground_truth.json` never reach the database.
- G2: Cases removed from the JSON stay in the database without any notice.
- G3: Schema changes are one-off inline `ALTER`s with no record of what has been applied.
- G4: A malformed answer key (missing field, duplicate key) fails late, with a raw SQLAlchemy error or a silently skipped row.
- G5: Reset, backup and restore aren't documented beyond `down -v`.

## 3. Functional requirements

Each requirement has acceptance criteria (AC) that the tests in [tasks.md](tasks.md) check.

### FR-1 — Idempotent first-start setup
On an empty database, startup creates every table and seeds every tool and case.
- AC1: After the first start, the row counts equal `len(seed_data.TOOLS)` and the number of cases in the JSON.
- AC2: A second start with unchanged inputs changes no rows and creates no duplicates.

### FR-2 — Sync changed cases (closes G1)
When a case whose `key` already exists has different field values in `ground_truth.json`, startup updates that row to match.
- AC1: The changed `title`, `category`, `severity`, `target`, `description` or `fixture` is visible after restart.
- AC2: The row's `id` is unchanged, and every `review_run` that references it is kept.
- AC3: The startup log names each updated key, without printing field contents.

Tools are synced the same way from `seed_data.TOOLS`, matched by `slug`.

### FR-3 — Report removed cases (closes G2)
A case that is in the database but no longer in the JSON is never deleted automatically.
- AC1: Startup logs a warning listing the orphaned keys and how many runs each has.
- AC2: The dashboard keeps working. Orphaned cases simply don't appear in a suite unless their key prefix matches.

### FR-4 — Data integrity
The database itself (not only the form handler) rejects invalid results.
- AC1: A second `review_run` for the same (tool, case) is rejected.
- AC2: Negative counts and ratings outside 1–5 are rejected. A null rating is accepted.
- AC3: Rows violating AC1 or AC2 can't be inserted directly through SQLAlchemy either.

### FR-5 — Versioned schema migrations (closes G3)
Schema changes after the initial `create_all()` are applied as numbered migration steps, recorded in a `schema_version` table.
- AC1: Each migration runs at most once per database. The recorded version equals the highest migration applied.
- AC2: The existing nullable-ratings `ALTER` becomes migration 1, and applying it to a database that already has nullable columns is a no-op.
- AC3: A fresh database ends at the latest version without running steps that `create_all()` already covers.
- AC4: A failed migration stops startup with a clear error and doesn't record its version.

### FR-6 — Validated inputs and clear startup errors (closes G4)
- AC1: A missing `ground_truth.json` gives the current clear message.
- AC2: Invalid JSON, a non-array top level, a record with missing or unknown fields, a duplicate `key`, or a value longer than its column stops startup. The message names the offending key or index, without echoing case contents.
- AC3: If the database is unreachable, startup gives one clear message naming the host (never the password) instead of a raw traceback.

### FR-7 — Reset, backup and restore (closes G5)
`review-lab/README.md` documents copy-paste commands for:
- AC1: Resetting all results while keeping the schema and seeded cases.
- AC2: A full reset (`docker compose down -v`).
- AC3: Backing up with `mysqldump` through `docker compose exec db`, to a file that Git ignores.
- AC4: Restoring that backup into a fresh volume.

## 4. Constraints
- Never commit `ground_truth.json`. Never quote its targets or descriptions in specs, logs, tests or commits; tests use their own synthetic cases.
- Credentials in `.env.example` are local only and must not be reused.
- Everything must also run on SQLite (`DATABASE_URL=sqlite:///...`) for tests. MySQL-only steps must check `db.engine.dialect.name`.
- No new runtime dependencies unless the plan justifies them.
- Existing data in a user's `review_lab_mysql` volume must survive the upgrade.

## 5. Open questions
- Q1: Should FR-3 offer an explicit archive flag on a case instead of only warning?
- Q2: Should FR-7's backup be a script (`review-lab/scripts/backup.sh`) or documentation only?
- Q3: Should tests also run against MySQL in Docker, or is SQLite enough for this local tool?
