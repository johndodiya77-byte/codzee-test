# Review Lab

A local Flask + MySQL dashboard for a small, repeatable comparison of the GitHub review apps installed on `codzee-test`. It records human-adjudicated outcomes and exports the log as CSV.

## Start the web app

1. Install and open Docker Desktop.
2. In Terminal, move into this folder and create a local environment file:

   ```sh
   cd "/Users/hetgajera/Library/Mobile Documents/com~apple~CloudDocs/codzee test/codzee-practice/review-lab"
   cp .env.example .env
   ```

3. Keep the provided `ground_truth.json` file in this folder. It is intentionally excluded from Git so the expected findings are not visible in the GitHub review PR. Do not upload or share this file with the review apps.
4. Start MySQL and the web app:

   ```sh
   docker compose up --build
   ```

5. Open [http://127.0.0.1:5050](http://127.0.0.1:5050). The app creates its tables and seeds its tool list and cases on first startup.
6. Stop it with `Control-C` in the Terminal window. `docker compose down` stops the containers and keeps the database volume. `docker compose down -v` also deletes the saved benchmark results.

The app binds only to your own computer (`127.0.0.1`); it has no sign-in and is not intended for public deployment. `.env` is ignored by Git. Example credentials are local-only—do not reuse them for another service.

## What to do in the app

1. Open a test PR in GitHub that includes either `benchmark_fixtures/targets.py` for the original mixed cases or `benchmark_fixtures/security_targets.py` for the security-only set of twelve cases. Keep each comparison on one commit so every reviewer sees the same code.
2. Wait for the installed reviewers to finish. Record results separately for Codzee, CodeRabbit, Qodo, Greptile, Bito, CodeAnt, SonarQube Cloud, and Sourcery.
3. For each tool and case, decide whether the registered target was found. Count other findings as **additional valid** only after checking the code yourself. Count **false positives** only when the comment is not a real defect or useful review suggestion. Duplicates are separate from false positives.
4. Give actionability and explanation clarity a 1–5 score; record time-to-review if you tracked it.
5. Use the CSV export to share the results with your mentor.

One result per tool/case is allowed. To replace an entry, delete it from the results log and record the corrected one.

## How scores work

- **Precision** = verified valid findings / all findings counted as valid or false positive.
- **Recall** = registered target issues found / benchmark cases evaluated.
- **F1** = harmonic mean of precision and recall.
- **Human rating** = average of your 1–5 actionability, explanation clarity, and severity accuracy ratings.

The registered target is one issue per case. Reviewers may find other real issues; human verification is required before labeling them. This small educational fixture set is not a scientific benchmark and cannot establish a universal winner. See `../docs/SECURITY_REVIEW_BENCHMARK.md` for the security-only comparison protocol.

## Safety boundaries

`benchmark_fixtures/targets.py` and `benchmark_fixtures/security_targets.py` contain isolated toy snippets for a reviewer to inspect. The snippets are not imported or executed by the dashboard. Do not connect them to live services, add real credentials, use customer or company code, or merge the practice PR into a production project. Keep app access limited to this public test repository.
