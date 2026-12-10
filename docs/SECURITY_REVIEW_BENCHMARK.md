# Security reviewer benchmark

This benchmark compares the security findings reported by the review tools installed on the test repository. It adds twelve isolated, intentionally flawed Python snippets in `review-lab/benchmark_fixtures/security_targets.py`. The local Review Lab dashboard records whether each reviewer reports each target, along with verified additional findings, false positives, duplicates, review time, and human ratings.

## Safety and key handling

- The snippets are static review targets. The dashboard does not import or execute them. Never run them, connect them to a service, or copy them into a real application.
- The fixture includes one recognizable example credential pattern used only to exercise secret detection; it is not a real credential. Do not add real credentials to the repository.
- The private expected-results file is `review-lab/ground_truth.json`. It is ignored by Git. Keep it local and never attach it to the review pull request or share it with reviewer apps.
- Do not put an OpenAI API key in source, a pull request, chat, screenshots, or an issue. If a key is exposed, revoke it in the API key dashboard, review usage, and contact OpenAI Support if you see activity you did not authorize.

The exact case-to-finding answer key stays in the ignored local `ground_truth.json`; it is intentionally omitted from this document and the pull request so it does not tell reviewers what to report. Human reviewers must confirm each tool finding against the code. A tool completing successfully does not mean it found every target or that a pull request is safe.

## Procedure

1. Revoke any key that has been pasted or committed. Use a fresh, separate key only if a future experiment actually requires API access; this static benchmark does not need one.
2. Start Review Lab locally and keep `ground_truth.json` on the local machine.
3. Create a test pull request containing the security fixture file. Do not include the private answer key or real credentials.
4. Wait for each installed reviewer to finish on the same commit. Save its comments and status for the evidence record.
5. For every tool and case, record a target hit only after confirming that the comment identifies the intended issue. Record other valid issues, false positives, and duplicate comments separately.
6. Enter results in the dashboard and export the CSV. Compare recall, precision, F1, review time, actionability, clarity, and severity accuracy. Keep unavailable or incomplete scans separate from misses.

This small educational benchmark supports a comparison of these tools on these fixtures only. It is not a security certification or a universal ranking. Do not use it as a production merge gate.
