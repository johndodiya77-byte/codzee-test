import csv
import io
import json
import os
import secrets
from datetime import datetime, timezone
from pathlib import Path

from flask import Flask, Response, flash, redirect, render_template, request, url_for
from flask_sqlalchemy import SQLAlchemy
from flask_wtf.csrf import CSRFProtect
from sqlalchemy import CheckConstraint, UniqueConstraint, inspect, text
from urllib.parse import urlparse

from seed_data import TOOLS

# Tests point REVIEW_LAB_GROUND_TRUTH at a synthetic answer key so the private one is never read.
GROUND_TRUTH_PATH = Path(os.getenv("REVIEW_LAB_GROUND_TRUTH") or Path(__file__).with_name("ground_truth.json"))
if not GROUND_TRUTH_PATH.exists():
    raise RuntimeError(f"Missing answer key {GROUND_TRUTH_PATH.name}. Copy it from your original working folder; never commit or upload it.")
CASES = json.loads(GROUND_TRUTH_PATH.read_text(encoding="utf-8"))
SUITES = {"security": "SEC-", "mixed": "CASE-", "full": "BENCH-"}
SUITE_LABELS = {"security": "security", "mixed": "mixed", "full": "full code review"}
# Control cases contain no defect; they measure false alarms and are excluded from recall.
CONTROL_CATEGORY = "Control (no defect)"

app = Flask(__name__)
app.config["SECRET_KEY"] = os.getenv("FLASK_SECRET_KEY") or secrets.token_urlsafe(32)
app.config["SQLALCHEMY_DATABASE_URI"] = os.getenv(
    "DATABASE_URL",
    "mysql+pymysql://review_lab:review_lab_local_only@127.0.0.1:3306/review_lab?charset=utf8mb4",
)
app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False
db = SQLAlchemy(app)
CSRFProtect(app)


class ReviewTool(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    slug = db.Column(db.String(40), unique=True, nullable=False)
    name = db.Column(db.String(100), nullable=False)
    kind = db.Column(db.String(100), nullable=False)


class BenchmarkCase(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    key = db.Column(db.String(30), unique=True, nullable=False)
    title = db.Column(db.String(180), nullable=False)
    category = db.Column(db.String(80), nullable=False)
    severity = db.Column(db.String(20), nullable=False)
    target = db.Column(db.Text, nullable=False)
    description = db.Column(db.Text, nullable=False)
    fixture = db.Column(db.String(200), nullable=False)


class ReviewRun(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    tool_id = db.Column(db.Integer, db.ForeignKey("review_tool.id"), nullable=False)
    case_id = db.Column(db.Integer, db.ForeignKey("benchmark_case.id"), nullable=False)
    pr_url = db.Column(db.String(500), nullable=True)
    expected_found = db.Column(db.Boolean, nullable=False)
    additional_valid = db.Column(db.Integer, nullable=False, default=0)
    false_positives = db.Column(db.Integer, nullable=False, default=0)
    duplicates = db.Column(db.Integer, nullable=False, default=0)
    duration_seconds = db.Column(db.Integer, nullable=True)
    actionability = db.Column(db.Integer, nullable=True)
    clarity = db.Column(db.Integer, nullable=True)
    severity_accuracy = db.Column(db.Integer, nullable=True)
    notes = db.Column(db.Text, nullable=True)
    created_at = db.Column(db.DateTime, nullable=False, default=lambda: datetime.now(timezone.utc))
    tool = db.relationship("ReviewTool")
    case = db.relationship("BenchmarkCase")
    __table_args__ = (
        CheckConstraint("additional_valid >= 0", name="ck_run_additional_valid_nonnegative"),
        CheckConstraint("false_positives >= 0", name="ck_run_false_positives_nonnegative"),
        CheckConstraint("duplicates >= 0", name="ck_run_duplicates_nonnegative"),
        CheckConstraint("actionability BETWEEN 1 AND 5", name="ck_run_actionability_range"),
        CheckConstraint("clarity BETWEEN 1 AND 5", name="ck_run_clarity_range"),
        CheckConstraint("severity_accuracy BETWEEN 1 AND 5", name="ck_run_severity_accuracy_range"),
        UniqueConstraint("tool_id", "case_id", name="uq_one_run_per_tool_case"),
    )


def seed_database():
    for slug, name, kind in TOOLS:
        if not ReviewTool.query.filter_by(slug=slug).first():
            db.session.add(ReviewTool(slug=slug, name=name, kind=kind))
    for item in CASES:
        if not BenchmarkCase.query.filter_by(key=item["key"]).first():
            db.session.add(BenchmarkCase(**item))
    db.session.commit()


def score_for(tool, cases, runs):
    case_ids = {case.id for case in cases}
    tool_runs = [run for run in runs if run.tool_id == tool.id and run.case_id in case_ids]
    control_ids = {case.id for case in cases if case.category == CONTROL_CATEGORY}
    total_cases = len(cases)
    target_cases = total_cases - len(control_ids)
    cases_scored = len({run.case_id for run in tool_runs})
    if not tool_runs:
        return {"tool": tool, "count": 0, "total_cases": total_cases, "precision": None, "recall": None, "f1": None, "control_false_alarms": None, "avg_rating": None, "avg_duration": None, "runs": []}
    target_runs = [run for run in tool_runs if run.case_id not in control_ids]
    found = sum(int(run.expected_found) for run in target_runs)
    tp = found + sum(run.additional_valid for run in tool_runs)
    fp = sum(run.false_positives for run in tool_runs)
    precision = tp / (tp + fp) if tp + fp else 0.0
    complete = target_cases > 0 and cases_scored == total_cases
    recall = found / target_cases if complete else None
    control_runs = [run for run in tool_runs if run.case_id in control_ids]
    control_false_alarms = sum(run.false_positives for run in control_runs) if control_runs else None
    f1 = (2 * precision * recall / (precision + recall)) if recall is not None and precision + recall else (0.0 if recall == 0 else None)
    rating_values = [value for run in tool_runs for value in (run.actionability, run.clarity, run.severity_accuracy) if value is not None]
    rating = sum(rating_values) / len(rating_values) if rating_values else None
    durations = [run.duration_seconds for run in tool_runs if run.duration_seconds is not None]
    return {
        "tool": tool,
        "count": cases_scored,
        "total_cases": total_cases,
        "precision": precision,
        "recall": recall,
        "f1": f1,
        "control_false_alarms": control_false_alarms,
        "avg_rating": rating,
        "avg_duration": round(sum(durations) / len(durations)) if durations else None,
        "runs": sorted(tool_runs, key=lambda run: run.created_at, reverse=True),
    }


@app.get("/")
def dashboard():
    suite = request.args.get("suite", "security")
    if suite not in SUITES:
        suite = "security"
    tools = ReviewTool.query.order_by(ReviewTool.name).all()
    prefix = SUITES[suite]
    cases = [case for case in BenchmarkCase.query.order_by(BenchmarkCase.key).all() if case.key.startswith(prefix)]
    case_ids = {case.id for case in cases}
    runs = ReviewRun.query.filter(ReviewRun.case_id.in_(case_ids)).all() if case_ids else []
    scores = [score_for(tool, cases, runs) for tool in tools]
    has_controls = any(case.category == CONTROL_CATEGORY for case in cases)
    return render_template("dashboard.html", tools=tools, cases=cases, scores=scores, runs=sorted(runs, key=lambda run: run.created_at, reverse=True), suite=suite, suite_label=SUITE_LABELS[suite], has_controls=has_controls, control_category=CONTROL_CATEGORY)


@app.get("/export.csv")
def export_csv():
    suite = request.args.get("suite", "security")
    prefix = SUITES.get(suite, SUITES["security"])
    output = io.StringIO(newline="")
    writer = csv.writer(output)
    writer.writerow(["tool", "case", "category", "expected_found", "additional_valid", "false_positives", "duplicates", "duration_seconds", "actionability", "clarity", "severity_accuracy", "pr_url", "notes"])
    runs = ReviewRun.query.order_by(ReviewRun.created_at).all()
    for run in runs:
        if run.case.key.startswith(prefix):
            writer.writerow([run.tool.name, run.case.key, run.case.category, run.expected_found, run.additional_valid, run.false_positives, run.duplicates, run.duration_seconds, run.actionability or "", run.clarity or "", run.severity_accuracy or "", run.pr_url or "", run.notes or ""])
    return Response(output.getvalue(), mimetype="text/csv", headers={"Content-Disposition": f"attachment; filename=review-lab-{suite}-results.csv"})


@app.post("/runs")
def add_run():
    try:
        tool_id = int(request.form["tool_id"])
        case_id = int(request.form["case_id"])
        additional_valid = int(request.form.get("additional_valid", "0"))
        false_positives = int(request.form.get("false_positives", "0"))
        duplicates = int(request.form.get("duplicates", "0"))
        duration = request.form.get("duration_seconds", "").strip()
        duration_seconds = int(duration) if duration else None
        def optional_rating(field):
            raw = request.form.get(field, "").strip()
            if not raw:
                return None
            value = int(raw)
            if value not in range(1, 6):
                raise ValueError("Ratings must be between 1 and 5, or left unrated.")
            return value

        actionability = optional_rating("actionability")
        clarity = optional_rating("clarity")
        severity_accuracy = optional_rating("severity_accuracy")
        expected_raw = request.form.get("expected_found")
        if expected_raw not in ("yes", "no"):
            raise ValueError("Choose whether the target issue was found.")
        expected_found = expected_raw == "yes"
        pr_url = request.form.get("pr_url", "").strip()
        if pr_url:
            parsed_url = urlparse(pr_url)
            if parsed_url.scheme != "https" or parsed_url.netloc != "github.com" or "/pull/" not in parsed_url.path:
                raise ValueError("Use a GitHub pull request URL (https://github.com/owner/repo/pull/number).")
        selected_suite = request.form.get("suite", "security")
        selected_case = db.session.get(BenchmarkCase, case_id)
        if not ReviewTool.query.get(tool_id) or selected_case is None:
            raise ValueError("Select a valid tool and benchmark case.")
        if selected_suite not in SUITES or not selected_case.key.startswith(SUITES[selected_suite]):
            raise ValueError("Choose a case from the selected benchmark set.")
        if selected_case.category == CONTROL_CATEGORY:
            expected_found = False
        if min(additional_valid, false_positives, duplicates) < 0 or (duration_seconds is not None and duration_seconds < 0):
            raise ValueError("Counts and duration cannot be negative.")
        run = ReviewRun(
            tool_id=tool_id,
            case_id=case_id,
            pr_url=pr_url or None,
            expected_found=expected_found,
            additional_valid=additional_valid,
            false_positives=false_positives,
            duplicates=duplicates,
            duration_seconds=duration_seconds,
            actionability=actionability,
            clarity=clarity,
            severity_accuracy=severity_accuracy,
            notes=request.form.get("notes", "").strip()[:2000] or None,
        )
        db.session.add(run)
        db.session.commit()
        flash("Review result saved.", "success")
    except (KeyError, ValueError) as error:
        db.session.rollback()
        flash(str(error) or "Please check the form values.", "error")
    except Exception:
        db.session.rollback()
        flash("A result already exists for this tool and case, or the database rejected the entry.", "error")
    suite = request.form.get("suite", "security")
    return redirect(url_for("dashboard", suite=suite if suite in SUITES else "security"))


@app.post("/runs/<int:run_id>/delete")
def delete_run(run_id):
    run = db.session.get(ReviewRun, run_id)
    if run:
        db.session.delete(run)
        db.session.commit()
        flash("Review result deleted.", "success")
    suite = request.form.get("suite", "security")
    return redirect(url_for("dashboard", suite=suite if suite in SUITES else "security"))


def initialize():
    with app.app_context():
        db.create_all()
        if db.engine.dialect.name == "mysql":
            columns = {column["name"]: column for column in inspect(db.engine).get_columns("review_run")}
            with db.engine.begin() as connection:
                for name in ("actionability", "clarity", "severity_accuracy"):
                    if name in columns and not columns[name]["nullable"]:
                        connection.execute(text(f"ALTER TABLE review_run MODIFY COLUMN {name} INTEGER NULL"))
        seed_database()


if __name__ == "__main__":
    initialize()
    app.run(host="0.0.0.0", port=5000, debug=False)
