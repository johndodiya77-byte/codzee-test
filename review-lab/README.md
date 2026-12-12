# Review Lab

A local Flask + MySQL dashboard for a small, repeatable comparison of the GitHub review apps installed on `codzee-test`. It records human-adjudicated outcomes and exports the log as CSV.

## Start the web app

1. Install and open Docker Desktop.
2. In Terminal, move into this folder and create a local environment file:

   ```sh
   cd "/Users/hetgajera/Library/Mobile Documents/com~apple~CloudDocs/codzee test/codzee-practice/review-lab"
   cp .env.example .env
   ```

3. Keep your private `ground_truth.json` file in this folder. It is intentionally excluded from Git so the expected findings are not visible in the GitHub review PR. The local copy for this benchmark must include the `SEC-01` through `SEC-12` records; the security benchmark entries have been added to this working copy. If setting up another machine, transfer the answer key privately, never through GitHub or a review app.
4. Start MySQL and the web app:

   ```sh
   docker compose up --build
   ```

5. Open [http://127.0.0.1:5050](http://127.0.0.1:5050). The app creates its tables and seeds its tool list and cases on first startup.
6. Stop it with `Control-C` in the Terminal window. `docker compose down` stops the containers and keeps the database volume. `docker compose down -v` also deletes the saved benchmark results.

The app binds only to your own computer (`127.0.0.1`); it has no sign-in and is not intended for public deployment. `.env` is ignored by Git. Example credentials are local-only—do not reuse them for another service.

## What to do in the app

1. Use the Security cases or Mixed cases selector to choose the set to score. The security set is selected by default. PR #6 contains the full security fixture file in its diff. If you run another round after that file has reached the base branch, create a fresh test branch from a base without the fixture and add a fresh copy under a new filename so reviewers see the complete fixture diff again.
2. Wait for the installed reviewers to finish. Record results separately for Codzee, CodeRabbit, Qodo, Greptile, Bito, CodeAnt, SonarQube Cloud, and Sourcery.
3. For each completed scan, record one result for every case in that set. If the scan is incomplete, leave unreviewed cases unrecorded; recall and F1 stay unavailable until all cases in the set are scored. Do not count an incomplete scan as a miss.
4. Count other findings as **additional valid** only after checking the code yourself. Count **false positives** only when the comment is not a real defect or useful review suggestion. Duplicates are separate from false positives.
5. Rate actionability, clarity, or severity accuracy only when there is reviewer feedback to assess; leave a rating blank when there is none. Record time-to-review if you tracked it.
6. Use the CSV export to share results for the selected set with your mentor.

One result per tool/case is allowed. To replace an entry, delete it from the results log and record the corrected one.

## How scores work

- **Precision** = verified valid findings / all findings counted as valid or false positive.
- **Recall** = registered target issues found / benchmark cases evaluated.
- **F1** = harmonic mean of precision and recall.
- **Human rating** = average of your 1–5 actionability, explanation clarity, and severity accuracy ratings.

The registered target is one issue per case. Reviewers may find other real issues; human verification is required before labeling them. This small educational fixture set is not a scientific benchmark and cannot establish a universal winner. See `../docs/SECURITY_REVIEW_BENCHMARK.md` for the security-only comparison protocol and `../docs/FULL_REVIEW_BENCHMARK.md` for the multi-file **Full review cases** set (`BENCH-*`), which also has control cases for measuring false alarms.

## Safety boundaries

`benchmark_fixtures/targets.py`, `benchmark_fixtures/security_targets.py` and `benchmark_fixtures/orderdesk/` contain isolated toy snippets for a reviewer to inspect. The snippets are not imported or executed by the dashboard. Do not connect them to live services, add real credentials, use customer or company code, or merge the practice PR into a production project. Keep app access limited to this public test repository.
