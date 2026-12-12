# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## What this repo is

A sandbox for learning PR review workflows and comparing the GitHub review apps (Codzee, CodeRabbit, Qodo, Greptile, Bito, CodeAnt, SonarQube Cloud, Sourcery) installed on the `codzee-test` GitHub repository. It has two independent parts:

- `src/tasks.py` + `tests/`: a tiny in-memory task list, standard library only, no install step (Python 3.10+). The branches `feature/add-priority`, `bugfix/empty-title`, `feature/due-date` and `security/input-validation` each make one small change from the same baseline, for review practice.
- `review-lab/`: a Flask + MySQL dashboard (Docker Compose) where a human records each reviewer's results against benchmark cases and gets precision, recall and F1.

## Commands

```sh
# Task-list tests (run from repo root)
python3 -m unittest discover -s tests -v
python3 -m unittest tests.test_tasks.TaskTests.test_add_and_list   # single test

# Review Lab (from review-lab/)
cp .env.example .env
docker compose up --build      # http://127.0.0.1:5050
docker compose down            # keeps the MySQL volume
docker compose down -v         # also deletes recorded results
```

Review Lab has no test suite or linter.

## Review Lab architecture

- `app.py` is the whole app: models (`ReviewTool`, `BenchmarkCase`, `ReviewRun`), scoring (`score_for`), routes (`/`, `/export.csv`, `POST /runs`, `POST /runs/<id>/delete`), and `initialize()`, which runs `db.create_all()`, applies a small in-place MySQL migration (rating columns made nullable) and seeds the database. There is no Alembic. Any schema change on an existing volume has to be handled in `initialize()` or by recreating the volume.
- **Cases come from `review-lab/ground_truth.json`**, a private answer key that Git ignores. The app raises at import if the file is missing. Each record maps directly onto `BenchmarkCase(**item)` and is seeded by `key`, so editing an already-seeded case in the JSON does not update the DB row.
- Suites are chosen by key prefix (`SUITES`: `SEC-` security, `CASE-` mixed, `BENCH-` full multi-file suite), and the dashboard's `?suite=` param defaults to `security`. Cases whose category is `CONTROL_CATEGORY` contain no defect: they are excluded from recall, `expected_found` is forced to false, and their false positives are reported as "control false alarms". Tools are seeded from `seed_data.TOOLS`.
- Scoring rules: one `ReviewRun` per (tool, case), enforced by a unique constraint; to correct one, delete it and record it again. Precision counts `expected_found + additional_valid` against `false_positives`, and duplicates are excluded. Recall and F1 stay `None` until every case in the suite has a run for that tool, so an incomplete scan must not count as misses. Ratings (1–5) are nullable and averaged only when present.
- The port is bound to `127.0.0.1` only. CSRF is on (Flask-WTF). There is no auth, by design, because it is local only.

## Benchmark fixtures: rules that matter

- `review-lab/benchmark_fixtures/targets.py` (mixed `CASE-*`), `security_targets.py` (twelve `SEC-*` cases) and the `orderdesk/` package (`BENCH-*`, see `docs/FULL_REVIEW_BENCHMARK.md`) are **deliberately flawed** static snippets for reviewer apps to find. Don't fix them, import them, or execute them. The app never touches them.
- **Never commit, print into a PR, or reveal the contents of `ground_truth.json`**, and don't add hints about the intended findings to fixtures, docs or commit messages. The point is that reviewer apps can't see the answer key.
- The security fixture includes one fake credential pattern on purpose, to exercise secret detection. Never add real credentials anywhere.
- For a new benchmark round after a fixture has been merged to the base branch, add a fresh copy of the fixture under a new filename on a branch that doesn't already have it, so reviewers see the full diff again (see `docs/SECURITY_REVIEW_BENCHMARK.md`).

## Spec-driven development

Feature specs live in `specs/<feature>/`: `spec.md` (requirements with acceptance criteria) → `plan.md` (design) → `tasks.md` (ordered checklist). Implement from `tasks.md` in order, and update the spec first if the requirements change. The current spec is `specs/database-setup/`.

## Docs

- `docs/REVIEWER_BENCHMARK.md` and `docs/SECURITY_REVIEW_BENCHMARK.md`: the human protocol for running and labelling a comparison.
- `docs/PRODUCT_TOUR.md`: a walkthrough of the Codzee UI.
- Pushing, opening PRs and connecting remotes are intentionally manual, and practice PRs are closed without merging unless the mentor says otherwise.
