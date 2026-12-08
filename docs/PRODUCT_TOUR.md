# Codzee product tour and practice plan

Use this as a screen-by-screen checklist. Your screenshots show a connected `codzee-test` repository with no reviews or scans yet. Labels and entitlements can vary by plan, provider, and account role; confirm live behavior in your account.

## 1. Establish a safe sandbox

1. Ask your mentor which GitHub account and repository you may connect. Never disconnect or change the existing `codzee-test` integration as part of exploration.
2. Use a new disposable repository with no customer data, secrets, or proprietary code. The local project in this folder is a starter only; Codzee cannot review it until you intentionally create and connect a remote and open a PR.
3. The screenshots show a trial begins with the first reviewed PR, so coordinate before starting if billing or trial status matters.

## 2. Dashboard

Open **Dashboard**. The screenshot's onboarding card says Codzee reviews a PR when opened and again on each push; older PRs may need `@codzee review`. Findings appear in GitHub and in Codzee. Explore date ranges (7/14/30 days/custom), organization metrics, review runs, finding breakdown, PR activity, needs-attention, average cycle time, active team members, and the security announcement.

Metrics shown include PRs reviewed, findings, awaiting review, acceptance rate, and AI code percentage. Empty values in the screenshot mean there is no review history yet, not that the feature is broken. Hover the info icons and record each metric's definition and time window.

## 3. Inbox

Open **Inbox**. It groups requested reviews and changed pushes under **Your turn**, your PRs under **Your PRs** (awaiting review/approved), review history, and security scans/fixes. Use the repository filter and date filter. A requested-review item leaves when you respond on GitHub or the PR closes. Ask your mentor to provide a safe PR if this account has no items.

## 4. Repositories

Open **Repositories**, then a connected repo. Review its PRs and findings. The screenshot's Settings → Repositories page shows connected repos and visibility, repository-specific settings, and disconnected repos. Removing a disconnected repo's history is described as permanent; do not test deletion on real data. Add/remove access through GitHub's app installation flow, with an admin.

## 5. Reports

Open **Reports**. Compare 7/14/30-day/custom ranges, inspect member totals (PRs authored/merged/reviewed, lines added, status), and try **Export Excel** only if you have permission and the data is safe to export. The screenshot's zero counts are expected before a reviewed/merged PR exists.

## 6. Security scans

Open **Security** and read the privacy/consent panel before enabling anything. The screenshot says scans use an isolated sandbox, read-only access, do not run code, and retain findings rather than a lasting repo copy; it also says files checked by AI go to Codzee's AI provider. An organization admin must confirm authority and accept scan terms. Only then start a scan on a disposable approved repo. Explore findings by severity, status, CVSS/CWE, PDF/JSON reports, and (for eligible vulnerable npm dependencies) the proposed fix PR. A scan is not a penetration test. Never add a real secret to trigger detection; use a dedicated test fixture approved by your mentor.

## 7. Ask Codzee and PR review

On an approved test PR, inspect the single evolving summary, verdict, severity/confidence, inline comments, suggested reviewer, nice-to-haves, and fixed findings. Ask `@codzee` a narrow question, then ask it to review again after a harmless push. Small suggestions may be applied from GitHub; larger changes can provide a prompt for your coding assistant. Review all suggestions yourself and run tests. Do not merge a practice PR without mentor approval.

## 8. Settings

The screenshots list **Review behavior**, **Review rules**, **Reviewer routing**, **Integrations**, **Test coverage**, **Repositories**, and account areas for Profile, Notifications, VS Code, plus Billing. Review read-only first. Review rules express team policy in plain language. Routing uses code ownership/activity/history signals (per docs). Test coverage reads existing CI coverage artifacts; don't alter org CI just to explore. Change settings only in the approved sandbox, and write down before/after behavior.

## 9. Team, Billing, help, appearance

**Team** manages membership/roles; **Billing** shows plan/trial details; **Help & feedback** links support; top controls include Ask Codzee, theme, notifications, and profile/account switching. Avoid inviting people, changing roles, or changing billing during exploration without mentor direction.

## Suggested branch-by-branch exercise

Branches are independent and start at the same baseline. On each branch, inspect its one small code change, run tests, make a PR only in the approved disposable remote, examine Codzee's result, then close it without merging unless your mentor says otherwise.

1. `feature/add-priority`: add a priority field. Ask whether defaults and allowed values are clear.
2. `bugfix/empty-title`: reject blank titles. Consider whitespace-only input and error behavior.
3. `feature/due-date`: add an optional due-date field. Consider invalid dates/time zones.
4. `security/input-validation`: add validation for title type/length. Consider abuse cases and whether the API boundary is explicit.

## Mentor-ready observations and improvement ideas

- The dashboard's empty-state checklist is useful; consider an explicit **Create a safe sample PR** walkthrough that cannot touch a production repository.
- Explain each KPI's denominator and counting rules beside the information icon, and distinguish “no data” from a measured zero (the screenshot already uses dashes for some metrics).
- Make security consent, data handling, AI provider sharing, and scan limits easy to review before the admin starts a scan.
- Add a clear preview of permissions and irreversible effects before repo removal, export, or fix-PR creation.
- Keep review findings concise and confidence-calibrated; surface false-positive feedback and explain whether/where it updates future reviews.
- Inbox could benefit from a visible count per queue and a direct link to the matching GitHub item; validate with users before recommending.

These are hypotheses from screenshots and public docs, not verified usability findings. Ask your mentor/product team for telemetry or user feedback before presenting them as confirmed issues.
