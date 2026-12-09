# Tiny Tasks — Codzee PR Review Practice

A deliberately small Python task-list service for learning a PR review workflow. This repository is a sandbox: do not connect it to a production repository or put real credentials in it.

## What is in this project

- `src/tasks.py`: in-memory task functions (no server, database, or external services).
- `tests/test_tasks.py`: standard-library unit tests.
- `docs/PRODUCT_TOUR.md`: a guided Codzee product tour and mentor-ready notes.
- `docs/REVIEWER_BENCHMARK.md`: a step-by-step comparison plan for the review apps installed on the GitHub test repository.
- `review-lab/`: a local Flask + MySQL web app that records human-labeled reviewer results.
- Branches: `feature/add-priority`, `bugfix/empty-title`, `feature/due-date` and `security/input-validation` are created locally for practice.

## Start locally

Requires Python 3.10+. From this directory:

```sh
python3 -m unittest discover -s tests -v
python3 -c 'from src.tasks import add_task, list_tasks; add_task("Explore Codzee"); print(list_tasks())'
```

The project uses only the Python standard library. There is no install step.

The optional reviewer-comparison dashboard uses Docker, Flask, and MySQL. Follow [review-lab/README.md](review-lab/README.md) to start it.

## Local Git practice

```sh
git status --short --branch
git branch --list
git switch feature/add-priority
```

To create a real PR review in Codzee, you need a remote repository that your Codzee account is authorized to review and the Codzee GitHub App installed on it. First confirm with your mentor which account and repository are approved for the exercise. Then create the remote using GitHub's UI or `gh repo create`; pushing and opening a PR are external actions and are intentionally not automated here.
