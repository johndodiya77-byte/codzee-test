# Compare the installed code review tools

Your screenshot shows these GitHub Apps installed on `johndodiya77-byte/codzee-test`: Bito Code Review, CodeAnt AI, CodeRabbit, Codzee, Greptile, Qodo Code Review, SonarQube Cloud, and Sourcery AI.

## A. Start the local result tracker

Follow [review-lab/README.md](../review-lab/README.md) to start the Flask app and MySQL database with Docker Compose. It listens at `http://127.0.0.1:5050` and stores results in a local Docker volume.

## B. Prepare a comparable review

1. Keep the repository limited to this learning project. Do not add company code, customer data, access tokens, or actual secrets.
2. Open the reviewer-lab PR from `feature/reviewer-benchmark-app` to `main`. It includes the dashboard and twelve standalone fixture snippets. Add new fixture cases on this branch so the existing PR receives the updated review.
3. The installed apps may review automatically. If an older PR does not trigger a review, use that tool's documented request-review control or command from its own comment/status card.
4. Wait until the same PR has a completed result from each installed reviewer. Record missing/failed reviews as availability/setup observations separately; do not label them missed bugs.
5. Read and label one tool's findings before looking at another tool's comments, where practical. This reduces anchoring when deciding whether a finding is valid.

## C. Ground truth and categories

The web app reads the case titles and evaluation key from the local ignored file `review-lab/ground_truth.json`. Do not commit, push, or provide that file to a reviewer app; it would reveal the answer key and make the comparison less useful. The checked-in fixtures are standalone and are not imported into the tracker or run.

For each tool/case pair, record whether it found the registered issue, plus other human-verified findings, false positives, duplicates, review time, clarity, actionability, and your notes. The dashboard computes precision, recall and F1 from these labels and can export CSV.

## D. What to share with your mentor

Share the PR link, completed case count, each tool's scorecard, 2–3 representative correct findings, false positives, missed targets, and any setup failures. Describe results as observations from this small fixture set, not a claim that one reviewer is always better. A larger evaluation would repeat the process across more languages, PR sizes, codebases, and real-but-sanitized bug examples.

## E. Close out safely

Leave the practice PR open until you have captured the reviewer feedback, then close it without merging unless your mentor directs otherwise. Do not turn any review tool into a required branch-protection check for this experiment. Remove an app later through GitHub **Settings → Applications → Installed GitHub Apps → Configure** if you no longer want it to access this repository.
