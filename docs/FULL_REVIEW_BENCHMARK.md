# Full code review benchmark

This suite compares the installed GitHub review apps on a realistic, multi-file change instead of single-function snippets. The fixture is a small Flask-style "order desk" service in `review-lab/benchmark_fixtures/orderdesk/`, with 29 benchmark cases:

- **25 seeded defects (`BENCH-01`–`BENCH-25`)** spread across business logic, numeric precision, Python pitfalls, date/time handling, error handling, null handling, concurrency, performance, resource management, test quality, and security (authentication, authorization, injection, sensitive data, cryptography, denial of service).
- **Cross-file cases**: several defects can only be seen by reading a second file (a caller and the function it calls, or a setting and the code that uses it). They separate diff-only reviewers from codebase-aware ones.
- **4 control cases (`BENCH-C1`–`BENCH-C4`)**: code that looks suspicious but is correct. Any finding a tool reports on them is a false alarm. The dashboard leaves them out of recall and shows a separate **Control false alarms** column (lower is better).

The exact answers are only in the ignored local `review-lab/ground_truth.json`. Don't copy them into this repository, a PR, or a reviewer chat.

## Safety

The fixture code is never imported or run by the dashboard. Don't execute it, install it, or copy it into a real application. It needs environment variables that don't exist and talks to placeholder `.example` hosts. The test file is named `pricing_tests.py` so default `pytest`/`unittest` discovery won't collect it.

## Run a round

1. Commit this doc and the dashboard changes to the base branch first, **separately** from the fixture. That keeps the review PR's diff free of any text calling the code a benchmark.
2. Create a fresh branch from that base, add only the `orderdesk/` folder, and open a PR with a neutral title and description, such as "Add order desk service". Every installed reviewer then sees the same complete diff.
3. Wait for every reviewer to finish on the same commit. Use a tool's documented re-review command only if it didn't trigger.
4. Start Review Lab and select **Full review cases**. For each completed review, record one row per case, all 29 including controls:
   - Target cases: **Yes** only if a comment identifies the registered defect (right location and right reason).
   - Control cases: choose **No**. Enter any finding the tool made about that code as a false alarm.
   - Other real issues: add them under **Other valid findings** only after you've verified them yourself. Realistic code can contain more than the registered defects.
5. Export the CSV. Compare recall, precision, F1, control false alarms, review time, and the human ratings. Also compare recall per category, especially on the cross-file cases.
6. Close the PR without merging. For a later round, repeat step 2 with a renamed copy of the folder so the diff is complete again.

Results describe these tools on this fixture only. They aren't a universal ranking.
